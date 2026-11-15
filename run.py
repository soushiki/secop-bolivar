"""Pipeline: (fetch) -> clean -> SQLite -> SQL queries -> REPORT.md + CLEANING-LOG.md.

    python run.py            # download fresh data, then build everything
    python run.py --no-fetch # rebuild from data/raw/*.csv already on disk
"""
from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime, timezone

import pandas as pd

from secop import clean, config, fetch


def load_db(c: pd.DataFrame, a: pd.DataFrame) -> sqlite3.Connection:
    config.DB.parent.mkdir(parents=True, exist_ok=True)
    if config.DB.exists():
        config.DB.unlink()
    con = sqlite3.connect(config.DB)
    c = c.copy()
    for col in ["fecha_de_firma", "fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato"]:
        c[col] = c[col].dt.strftime("%Y-%m-%dT%H:%M:%S")
    a = a.copy()
    a["fecharegistro"] = a["fecharegistro"].dt.strftime("%Y-%m-%dT%H:%M:%S")
    c.to_sql("contratos", con, index=False)
    a.to_sql("adiciones", con, index=False)
    con.execute("CREATE INDEX ix_c_id ON contratos(id_contrato)")
    con.execute("CREATE INDEX ix_c_nit ON contratos(nit_entidad)")
    con.execute("CREATE INDEX ix_a_id ON adiciones(id_contrato)")
    con.commit()
    return con


def md_table(df: pd.DataFrame) -> str:
    def fmt(v):
        if pd.isna(v):
            return ""
        if isinstance(v, float):
            return f"{v:,.2f}".rstrip("0").rstrip(".") if v % 1 else f"{v:,.0f}"
        if isinstance(v, int):
            return f"{v:,}"
        return str(v).replace("|", "/")
    head = "| " + " | ".join(df.columns) + " |"
    sep = "|" + "|".join("---:" if pd.api.types.is_numeric_dtype(df[c]) else "---"
                         for c in df.columns) + "|"
    plain = {c for c in df.columns if c.startswith("anio")}  # years: no thousands comma
    rows = ["| " + " | ".join(str(v) if c in plain and not pd.isna(v) else fmt(v)
                              for c, v in zip(df.columns, r)) + " |"
            for r in df.itertuples(index=False)]
    return "\n".join([head, sep, *rows])


def headline(con: sqlite3.Connection) -> dict:
    q = """
    WITH n_adic AS (SELECT id_contrato, SUM(clase='adicion_valor') n,
                           SUM(clase IN ('adicion_valor','adicion_sin_detalle')) n_max
                    FROM adiciones GROUP BY id_contrato)
    SELECT COUNT(*) contratos,
           COUNT(DISTINCT c.nit_entidad) entidades,
           SUM(modalidad_familia='Directa') directa,
           SUM(COALESCE(a.n, 0) > 0) con_adicion,
           SUM(COALESCE(a.n_max, 0) > 0) con_adicion_max,
           SUM(CASE WHEN NOT flag_valor_no_positivo THEN valor_del_contrato END) valor,
           SUM(CASE WHEN modalidad_familia='Directa' AND NOT flag_valor_no_positivo
                    THEN valor_del_contrato END) valor_directa
    FROM contratos c LEFT JOIN n_adic a ON a.id_contrato = c.id_contrato
    """
    return dict(pd.read_sql(q, con).iloc[0])


def write_report(con: sqlite3.Connection) -> None:
    h = headline(con)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = [
        "# Report: public contracting in Bolívar, SECOP II (2022–2025)",
        "",
        f"Generated {now} by `python run.py` from datos.gov.co. Numbers change as entities "
        "keep registering contracts and amendments. Values are in COP *miles de millones* "
        "(10^9 pesos), column `_cop_mm`.",
        "",
        f"- Contracts signed 2022–2025 by **{int(h['entidades'])}** public bodies in Bolívar: "
        f"**{int(h['contratos']):,}**.",
        f"- Contratación directa: **{100 * h['directa'] / h['contratos']:.1f}%** of contracts, "
        f"**{100 * h['valor_directa'] / h['valor']:.1f}%** of contract value.",
        f"- Contracts with at least one registered value addition: "
        f"**{100 * h['con_adicion'] / h['contratos']:.1f}%** "
        f"(up to {100 * h['con_adicion_max'] / h['contratos']:.1f}% counting additions whose "
        "text does not say money or time).",
        "",
        "Interpretation and recommendation: [FINDINGS.md](FINDINGS.md). "
        "Cleaning rules and counts: [CLEANING-LOG.md](CLEANING-LOG.md).",
        "",
    ]
    for path in sorted(config.SQL_DIR.glob("*.sql")):
        sql = path.read_text(encoding="utf-8")
        comments = [ln[2:].strip() for ln in sql.splitlines() if ln.startswith("--")]
        df = pd.read_sql(sql, con)
        out += [f"## {comments[0]}", ""]
        if len(comments) > 1:
            out += [" ".join(comments[1:]), ""]
        out += [f"Query: [`sql/{path.name}`](sql/{path.name})", "", md_table(df), ""]
    (config.ROOT / "REPORT.md").write_text("\n".join(out), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true", help="use data/raw/*.csv on disk")
    args = ap.parse_args()
    if not args.no_fetch:
        fetch.main()
    c, a, log = clean.run()
    clean.write_log(log, config.ROOT / "CLEANING-LOG.md")
    con = load_db(c, a)
    write_report(con)
    con.close()
    print("Wrote REPORT.md, CLEANING-LOG.md and", config.DB.name)


if __name__ == "__main__":
    main()
