"""Clean the raw CSVs and record every rule applied, with how many rows it touched.

Rules never silently drop data: a row is either kept, kept with a flag, or
dropped with a counted reason that ends up in CLEANING-LOG.md.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

import pandas as pd

from . import config

# Families group the 13 raw modality labels into the four the questions use.
MODALIDAD_FAMILIA = {
    "contratación directa": "Directa",
    "contratación directa (con ofertas)": "Directa",
    "contratación régimen especial": "Régimen especial",
    "contratación régimen especial (con ofertas)": "Régimen especial",
    "mínima cuantía": "Competitiva",
    "selección abreviada de menor cuantía": "Competitiva",
    "seleccion abreviada menor cuantia sin manifestacion interes": "Competitiva",
    "selección abreviada subasta inversa": "Competitiva",
    "licitación pública": "Competitiva",
    "licitación pública obra publica": "Competitiva",
    "concurso de méritos abierto": "Competitiva",
    "enajenación de bienes con subasta": "Otra",
    "enajenación de bienes con sobre cerrado": "Otra",
}


@dataclass
class Log:
    steps: list[dict] = field(default_factory=list)

    def add(self, table: str, rule: str, rows: int, action: str) -> None:
        self.steps.append({"table": table, "rule": rule, "rows": int(rows), "action": action})


def normalize_name(name: object) -> str:
    """Upper-case, single spaces, no trailing punctuation (e.g. 'GOBERNACIÓN DE BOLÍVAR//')."""
    if not isinstance(name, str):
        return ""
    s = unicodedata.normalize("NFC", name)
    # Windows-1252 dashes decoded as C1 control characters ('RAMA JUDICIAL \x96 ...').
    s = s.translate({0x96: "-", 0x97: "-"})
    s = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", s).strip().upper()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[\s/\\.,;:\-]+$", "", s)
    return s


def modalidad_familia(raw: object) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return "Sin dato"
    return MODALIDAD_FAMILIA.get(raw.strip().lower(), "Otra")


def clean_contratos(df: pd.DataFrame, log: Log) -> pd.DataFrame:
    t = "contratos"
    log.add(t, "raw rows downloaded", len(df), "-")
    df = df.copy()

    dup = df.duplicated("id_contrato", keep="first")
    log.add(t, "duplicate id_contrato", dup.sum(), "dropped (kept first)")
    df = df[~dup]

    no_id = df["id_contrato"].isna() | (df["id_contrato"].astype(str).str.strip() == "")
    log.add(t, "missing id_contrato", no_id.sum(), "dropped")
    df = df[~no_id]

    # Entity names: normalize, then one canonical name per NIT (the most common).
    before = df["nombre_entidad"].copy()
    df["nombre_entidad"] = df["nombre_entidad"].map(normalize_name)
    log.add(t, "entity name changed by normalization (case, spaces, trailing '//')",
            (before != df["nombre_entidad"]).sum(), "rewritten")
    canon = (
        df.groupby(["nit_entidad", "nombre_entidad"]).size().reset_index(name="n")
        .sort_values(["nit_entidad", "n", "nombre_entidad"], ascending=[True, False, True])
        .drop_duplicates("nit_entidad").set_index("nit_entidad")["nombre_entidad"]
    )
    mapped = df["nit_entidad"].map(canon)
    changed = mapped.notna() & (mapped != df["nombre_entidad"])
    log.add(t, "entity with more than one name for the same NIT", changed.sum(),
            "renamed to the NIT's most common name")
    df.loc[changed, "nombre_entidad"] = mapped[changed]

    df["modalidad_familia"] = df["modalidad_de_contratacion"].map(modalidad_familia)
    labels = df["modalidad_de_contratacion"].fillna("").str.strip().str.lower()
    unknown = (labels != "") & ~labels.isin(MODALIDAD_FAMILIA.keys())
    log.add(t, "modality label not in the known list", unknown.sum(), "family 'Otra'")
    log.add(t, "modality missing", (labels == "").sum(), "family 'Sin dato'")

    df["estado_contrato"] = df["estado_contrato"].fillna("").str.strip().str.capitalize()

    for col in ["fecha_de_firma", "fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato"]:
        parsed = pd.to_datetime(df[col], errors="coerce", format="ISO8601")
        bad = parsed.isna() & df[col].notna() & (df[col].astype(str).str.strip() != "")
        log.add(t, f"unparseable {col}", bad.sum(), "set empty")
        df[col] = parsed
    df["anio_firma"] = df["fecha_de_firma"].dt.year.astype("Int64")

    df["flag_fechas_invertidas"] = (
        df["fecha_de_fin_del_contrato"] < df["fecha_de_inicio_del_contrato"]
    ).fillna(False)
    log.add(t, "end date before start date", df["flag_fechas_invertidas"].sum(),
            "kept, flagged (excluded from duration figures)")

    df["valor_del_contrato"] = pd.to_numeric(df["valor_del_contrato"], errors="coerce")
    df["flag_valor_no_positivo"] = ~(df["valor_del_contrato"] > 0)
    log.add(t, "value zero, negative or missing", df["flag_valor_no_positivo"].sum(),
            "kept for counts, excluded from value sums")

    df["dias_adicionados"] = pd.to_numeric(df["dias_adicionados"], errors="coerce").fillna(0)
    neg = df["dias_adicionados"] < 0
    log.add(t, "negative dias_adicionados", neg.sum(), "set to 0")
    df.loc[neg, "dias_adicionados"] = 0

    log.add(t, "rows after cleaning", len(df), "-")
    return df


# Words that say the contract got an addition ("adición No. 1", "se adiciona",
# "adicional en tiempo y valor"). "modificaciones adicionales" does not count.
_ADD = re.compile(
    r"\badici[oó]n(?:es)?\b|\badicion(?:ar|a|ó|o|ado|ada|ando)\b|\badici[oó]nese\b"
    r"|\badicional(?:es)?\s+(?:en|al|no\.?|n[°º.]|nro|n[uú]mero|de\s+valor|y\s+pr|\d|cd|cps)"
    # the noun: "el presente adicional", "se anexa adicional", "ver adicional", or just "ADICIONAL"
    r"|\b(?:el|presente|un|anexa|ver|primer|segundo)\s+adicional\b|^\s*adicional\s*\.?\s*$",
    re.I,
)
_NEG = re.compile(r"\b(?:sin|ninguna|no\s+(?:se\s+)?\w+)\s+(?:\w+\s+){0,3}adici", re.I)
_VALUE = re.compile(r"\bvalor\b|\$|\bpesos\b|\bsuma\b|presupuest|\bcdp\b|\brecursos\b", re.I)
# "adicionar el plazo", "adición en tiempo": the addition itself is time.
_TIME_ONLY = re.compile(r"adici\w*\s+(?:en|de|del|el)\s+(?:el\s+)?(?:tiempo|plazo)", re.I)
_PRORROGA = re.compile(r"pr[oó]rrog", re.I)
_TIME = re.compile(r"\btiempo\b|\bplazo\b|\bmes(?:es)?\b|\bd[ií]as\b", re.I)

CLASES = ("adicion_valor", "adicion_sin_detalle", "solo_tiempo", "otra")


def clase_modificacion(tipo: object, descripcion: object) -> str:
    """Sort one modification row into a class.

    adicion_valor        labelled 'Adicion en el valor', or the text names an addition
                         together with money words (valor, $, pesos, suma, CDP...),
                         or an "adición y prórroga" pair
    adicion_sin_detalle  the text names an addition but not whether it is money or time
    solo_tiempo          the text names an addition of time only (plazo, meses, días)
    otra                 any other modification (supervisor change, suspension, closure...)
    """
    tipo = tipo if isinstance(tipo, str) else ""
    text = descripcion if isinstance(descripcion, str) else ""
    if tipo == "Adicion en el valor":
        return "adicion_valor"
    if tipo == "Reduccion en el valor" or not _ADD.search(text) or _NEG.search(text):
        return "otra"
    if _VALUE.search(text):
        return "adicion_valor"
    if _TIME_ONLY.search(text):
        return "solo_tiempo"
    # "Adición y prórroga": in Colombian contracting the adición is the money part
    # and the prórroga the time part, so the pair means both.
    if _PRORROGA.search(text):
        return "adicion_valor"
    if _TIME.search(text):
        return "solo_tiempo"
    return "adicion_sin_detalle"


def clean_adiciones(df: pd.DataFrame, contratos_ids: set[str], log: Log) -> pd.DataFrame:
    t = "modificaciones"
    log.add(t, "raw modification rows downloaded (all types)", len(df), "-")
    df = df.copy()
    dup = df.duplicated("identificador", keep="first")
    log.add(t, "duplicate identificador", dup.sum(), "dropped")
    df = df[~dup]
    inside = df["id_contrato"].isin(contratos_ids)
    log.add(t, "modification for a contract outside the Bolívar 2022-2025 set",
            (~inside).sum(), "dropped")
    df = df[inside]
    df["fecharegistro"] = pd.to_datetime(df["fecharegistro"], errors="coerce", format="ISO8601")

    df["clase"] = [clase_modificacion(a, b) for a, b in zip(df["tipo"], df["descripcion"])]
    labelled = (df["tipo"] == "Adicion en el valor").sum()
    log.add(t, "labelled 'Adicion en el valor' by the entity", labelled, "class adicion_valor")
    log.add(t, "other label, but the text describes a money addition",
            (df["clase"] == "adicion_valor").sum() - labelled, "class adicion_valor")
    log.add(t, "text names an addition, money or time not stated",
            (df["clase"] == "adicion_sin_detalle").sum(),
            "class adicion_sin_detalle (upper bound only)")
    log.add(t, "text names a time-only addition", (df["clase"] == "solo_tiempo").sum(),
            "class solo_tiempo (not counted as growth in value)")
    log.add(t, "any other modification", (df["clase"] == "otra").sum(), "class otra")
    df = df.drop(columns=["descripcion"])  # free text can hold personal names
    log.add(t, "rows after cleaning", len(df), "-")
    return df


def write_log(log: Log, path) -> None:
    lines = [
        "# Cleaning log",
        "",
        "Generated by `python run.py`. One line per rule; `rows` is how many rows it touched.",
        "",
        "| table | rule | rows | action |",
        "|---|---|---:|---|",
    ]
    for s in log.steps:
        lines.append(f"| {s['table']} | {s['rule']} | {s['rows']:,} | {s['action']} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run() -> tuple[pd.DataFrame, pd.DataFrame, Log]:
    log = Log()
    c = pd.read_csv(config.RAW / "contratos.csv", dtype=str, keep_default_na=False,
                    na_values=[""])
    c = clean_contratos(c, log)
    a = pd.read_csv(config.RAW / "adiciones.csv", dtype=str, keep_default_na=False,
                    na_values=[""])
    a = clean_adiciones(a, set(c["id_contrato"]), log)
    return c, a, log
