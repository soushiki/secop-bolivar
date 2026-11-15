"""Fixed settings for the pipeline: datasets, scope and the columns we keep."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "data" / "secop_bolivar.sqlite"
SQL_DIR = ROOT / "sql"

BASE_URL = "https://www.datos.gov.co/resource/"
CONTRATOS = "jbjy-vk9h"  # SECOP II - Contratos Electrónicos
ADICIONES = "cb9c-h8sn"  # SECOP II - Adiciones (contract modifications)

DEPARTAMENTO = "Bolívar"
FIRMA_DESDE = "2022-01-01T00:00:00"
FIRMA_HASTA = "2025-12-31T23:59:59"

PAGE = 50_000

# Only the public-body and contract fields the questions need. Supplier,
# legal-representative, bank and supervisor fields are never downloaded:
# many direct contracts go to natural persons, and their IDs and names are
# personal data that this analysis does not need.
CONTRATO_COLS = [
    "id_contrato",
    "nit_entidad",
    "nombre_entidad",
    "ciudad",
    "orden",
    "sector",
    "modalidad_de_contratacion",
    "justificacion_modalidad_de",
    "tipo_de_contrato",
    "estado_contrato",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "valor_del_contrato",
    "dias_adicionados",
]

# All modification rows for the Bolívar contracts. `descripcion` is needed to
# find additions filed as "Modificacion General"; it stays in data/raw (not
# committed) and only the derived class reaches the database.
ADICION_COLS = ["identificador", "id_contrato", "tipo", "descripcion", "fecharegistro"]
ID_BATCH = 300  # contract ids per request (keeps the URL well under limits)
