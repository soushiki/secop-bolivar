"""Offline tests for the cleaning rules and the SQL. All rows here are synthetic."""
import sqlite3

import pandas as pd
import pytest

import run
from secop import clean, config


# ---------- small helpers ----------

def contrato(**kw):
    base = {
        "id_contrato": "CO1.PCCNTR.1",
        "nit_entidad": "800",
        "nombre_entidad": "ALCALDIA DE PRUEBA",
        "ciudad": "Cartagena",
        "orden": "Territorial",
        "sector": "Servicio Público",
        "modalidad_de_contratacion": "Contratación directa",
        "justificacion_modalidad_de": "Servicios profesionales y apoyo a la gestión",
        "tipo_de_contrato": "Prestación de servicios",
        "estado_contrato": "En ejecución",
        "fecha_de_firma": "2024-02-01T10:00:00.000",
        "fecha_de_inicio_del_contrato": "2024-02-02T00:00:00.000",
        "fecha_de_fin_del_contrato": "2024-12-31T00:00:00.000",
        "valor_del_contrato": "10000000",
        "dias_adicionados": "0",
    }
    base.update(kw)
    return base


# ---------- name and modality ----------

@pytest.mark.parametrize("raw, expected", [
    ("GOBERNACIÓN DE BOLÍVAR//", "GOBERNACIÓN DE BOLÍVAR"),
    ("  alcaldía   de  turbaco ", "ALCALDÍA DE TURBACO"),
    ("ESE HOSPITAL.", "ESE HOSPITAL"),
    ("RAMA JUDICIAL \x96 DIRECCIÓN", "RAMA JUDICIAL - DIRECCIÓN"),
    (None, ""),
])
def test_normalize_name(raw, expected):
    assert clean.normalize_name(raw) == expected


@pytest.mark.parametrize("raw, fam", [
    ("Contratación directa", "Directa"),
    ("Contratación Directa (con ofertas)", "Directa"),
    ("Licitación pública Obra Publica", "Competitiva"),
    ("Mínima cuantía", "Competitiva"),
    ("Contratación régimen especial", "Régimen especial"),
    ("Algo nuevo", "Otra"),
    ("", "Sin dato"),
])
def test_modalidad_familia(raw, fam):
    assert clean.modalidad_familia(raw) == fam


# ---------- modification classes ----------

@pytest.mark.parametrize("tipo, text, clase", [
    ("Adicion en el valor", "Sin Descripción", "adicion_valor"),
    ("Modificacion General", "Se adiciona por la suma de $ 4.680.000 y un plazo de un mes",
     "adicion_valor"),
    ("Modificacion General", "ADICIONAL EN TIEMPO Y VALOR No. 1 AL CONTRATO", "adicion_valor"),
    ("Modificacion General", "ADICION N° 1 CDPS-012-2022", "adicion_sin_detalle"),  # CDPS is a
    ("Modificacion General", "Adición con nuevo CDP No. 45", "adicion_valor"),  # contract ref, CDP is money
    ("Modificacion General", "ADICION N° 1 AL CONTRATO PS-12", "adicion_sin_detalle"),
    ("Modificacion General", "Se requiere prorrogar y adicionar el plazo dos meses",
     "solo_tiempo"),
    ("Modificacion General", "ADICIÓN Y PRÓRROGA N° 01 DEL CONTRATO", "adicion_valor"),
    ("Modificacion General", "Adiciónese en tiempo y valor el contrato CD-7885", "adicion_valor"),
    ("Modificacion General", "Acta de modificación adicionando la suma de diez millones",
     "adicion_valor"),
    ("Modificacion General", "ADICIONAL 1 CPS-IDER-302-2023", "adicion_sin_detalle"),
    ("Modificacion General", "ADICIONAL NUMERO 1 AL CONTRATO", "adicion_sin_detalle"),
    ("Modificacion General", "Adición en tiempo del contrato 12", "solo_tiempo"),
    ("Modificacion General", "Se suscribe el presente adicional conforme al art. 40",
     "adicion_sin_detalle"),
    ("Modificacion General", "ADICIONAL", "adicion_sin_detalle"),
    ("Modificacion General", "ADICIONAL Y PRÓRROGA No. 1 AL CONTRATO", "adicion_valor"),
    ("Modificacion General", "Se requiere información adicional del contratista", "otra"),
    ("Modificacion General", "El CDP no respalda el 02 adicional", "otra"),  # negation wins
    ("No definido", "No fue necesario realizar modificaciones adicionales.", "otra"),
    ("No definido", "Terminación sin adición alguna", "otra"),
    ("Modificacion General", "Cambio de supervisor del contrato", "otra"),
    ("Reduccion en el valor", "Reducción del valor del contrato", "otra"),
    ("Modificacion General", None, "otra"),
])
def test_clase_modificacion(tipo, text, clase):
    assert clean.clase_modificacion(tipo, text) == clase


# ---------- table cleaning ----------

def test_clean_contratos_rules():
    df = pd.DataFrame([
        contrato(id_contrato="A", nombre_entidad="Alcaldia de Prueba"),
        contrato(id_contrato="A"),                                     # duplicate id
        contrato(id_contrato="B"),
        contrato(id_contrato="C", nombre_entidad="ALCALDIA DE PRUEBA//"),
        contrato(id_contrato="D", nombre_entidad="OTRO NOMBRE"),       # same NIT, rare name
        contrato(id_contrato="E", valor_del_contrato="0",
                 fecha_de_fin_del_contrato="2024-01-01T00:00:00.000"),  # flags
        contrato(id_contrato="F", dias_adicionados="-3", estado_contrato="terminado"),
    ])
    log = clean.Log()
    out = clean.clean_contratos(df, log)

    assert list(out["id_contrato"]) == ["A", "B", "C", "D", "E", "F"]
    assert set(out["nombre_entidad"]) == {"ALCALDIA DE PRUEBA"}
    e = out.set_index("id_contrato").loc["E"]
    assert bool(e["flag_valor_no_positivo"]) and bool(e["flag_fechas_invertidas"])
    f = out.set_index("id_contrato").loc["F"]
    assert f["dias_adicionados"] == 0 and f["estado_contrato"] == "Terminado"
    assert out["anio_firma"].iloc[0] == 2024
    rules = {s["rule"]: s["rows"] for s in log.steps}
    assert rules["duplicate id_contrato"] == 1
    assert rules["entity with more than one name for the same NIT"] == 1


def test_clean_adiciones_drops_outside_and_text():
    df = pd.DataFrame([
        {"identificador": "M1", "id_contrato": "A", "tipo": "Adicion en el valor",
         "descripcion": "x", "fecharegistro": "2024-05-01T00:00:00.000"},
        {"identificador": "M1", "id_contrato": "A", "tipo": "Adicion en el valor",
         "descripcion": "x", "fecharegistro": "2024-05-01T00:00:00.000"},
        {"identificador": "M2", "id_contrato": "Z", "tipo": "Adicion en el valor",
         "descripcion": "x", "fecharegistro": "2024-05-01T00:00:00.000"},
    ])
    out = clean.clean_adiciones(df, {"A"}, clean.Log())
    assert list(out["identificador"]) == ["M1"]
    assert "descripcion" not in out.columns


# ---------- SQL runs end to end on a tiny database ----------

@pytest.fixture
def con(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB", tmp_path / "t.sqlite")
    rows = [contrato(id_contrato=f"D{i}") for i in range(8)]
    rows += [contrato(id_contrato=f"L{i}", modalidad_de_contratacion="Licitación pública",
                      valor_del_contrato="90000000") for i in range(2)]
    c = clean.clean_contratos(pd.DataFrame(rows), clean.Log())
    a = clean.clean_adiciones(pd.DataFrame([
        {"identificador": "M1", "id_contrato": "L0", "tipo": "Adicion en el valor",
         "descripcion": "", "fecharegistro": "2024-06-01T00:00:00.000"},
        {"identificador": "M2", "id_contrato": "D0", "tipo": "Modificacion General",
         "descripcion": "Adición No. 1 al contrato", "fecharegistro": "2024-06-01T00:00:00.000"},
        {"identificador": "M3", "id_contrato": "D1", "tipo": "Modificacion General",
         "descripcion": "Cambio de supervisor", "fecharegistro": "2024-06-01T00:00:00.000"},
    ]), set(c["id_contrato"]), clean.Log())
    db = run.load_db(c, a)
    yield db
    db.close()


def test_every_sql_file_runs(con):
    files = sorted(config.SQL_DIR.glob("*.sql"))
    assert len(files) >= 6
    for path in files:
        df = pd.read_sql(path.read_text(encoding="utf-8"), con)
        # 02 and 04 keep only bodies with 300+ contracts, so they are empty here.
        if "HAVING COUNT(*) >= 300" not in path.read_text(encoding="utf-8"):
            assert len(df) > 0, path.name


def test_q2a_numbers(con):
    df = pd.read_sql((config.SQL_DIR / "03_adiciones_por_modalidad.sql").read_text("utf-8"), con)
    df = df.set_index("modalidad")
    assert df.loc["Directa", "contratos"] == 8
    assert df.loc["Directa", "con_adicion"] == 0        # D0's text gives no money word
    assert df.loc["Directa", "pct_max"] == 12.5         # ...but counts in the upper bound
    assert df.loc["Competitiva", "pct_con_adicion"] == 50.0


def test_headline(con):
    h = run.headline(con)
    assert h["contratos"] == 10 and h["directa"] == 8
    assert h["valor_directa"] / h["valor"] == pytest.approx(80e6 / 260e6)
