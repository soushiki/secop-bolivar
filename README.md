# secop-bolivar

[![ci](https://github.com/soushiki/secop-bolivar/actions/workflows/ci.yml/badge.svg)](https://github.com/soushiki/secop-bolivar/actions/workflows/ci.yml)

A data-cleaning and SQL project on Colombian public contracting. It takes the open
[SECOP II](https://www.colombiacompra.gov.co/) data from datos.gov.co, keeps the contracts
signed by public bodies in **Bolívar** from 2022 to 2025, cleans them, loads them into SQLite
and answers two questions:

1. **Which public bodies in Bolívar award the most contracts directly** (*contratación directa*,
   without a competitive process)?
2. **How often do contracts grow through additions** (*adiciones*) after they are signed?

- Results, regenerated every week: [REPORT.md](REPORT.md)
- What the numbers mean and one recommendation: [FINDINGS.md](FINDINGS.md)
- Every cleaning rule and how many rows it touched: [CLEANING-LOG.md](CLEANING-LOG.md)
- The SQL: [`sql/`](sql/)

## Data

| Dataset | ID | Used for |
|---|---|---|
| SECOP II – Contratos Electrónicos | [`jbjy-vk9h`](https://www.datos.gov.co/d/jbjy-vk9h) | one row per contract |
| SECOP II – Adiciones (contract modifications) | [`cb9c-h8sn`](https://www.datos.gov.co/d/cb9c-h8sn) | additions, extensions, other changes |

Both come from the Socrata SODA API, no key needed. The API cannot join the two datasets,
so `secop/fetch.py` sends the Bolívar contract ids in batches and gets back every
modification of those contracts.

**Personal data is never downloaded.** Many direct contracts go to individual people, so
supplier, legal-representative, bank and supervisor fields are left out of the request. The
free-text description of each modification is used only to classify it, and is dropped
before the database is built. Raw files stay in `data/`, which is not committed.

## The main cleaning problem: additions hidden in free text

SECOP II has a modification type called *Adición en el valor*. Counting only that label
says about 2% of contracts grow in value. Reading the rows shows that most entities file
additions as *Modificación General* and describe them in text ("ADICIONAL EN TIEMPO Y
VALOR No. 1…", "se adiciona por la suma de…"). With the text read, the figure is 13.7–20.0%:
only 14% of value additions carry the official label. `secop/clean.py` sorts every modification
into one of four classes from its label and text:

| Class | Meaning |
|---|---|
| `adicion_valor` | labelled as a value addition, or the text names an addition with money words (valor, $, pesos, suma, CDP), or an *adición y prórroga* pair (the *adición* is the money part) |
| `adicion_sin_detalle` | the text names an addition but not whether it adds money or time; counted only in the upper bound |
| `solo_tiempo` | the text names a time-only addition (plazo, meses, días) |
| `otra` | anything else: supervisor change, suspension, closure, "no additional changes" |

The rules, including the tricky negatives, are pinned by tests in
[`tests/test_clean.py`](tests/test_clean.py).

## Run it

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
python run.py            # downloads ~100k contracts and their modifications (about 10 min)
python run.py --no-fetch # rebuilds the report from data/raw on disk
```

Linux / macOS: the same with `source .venv/bin/activate`.

The download prints progress with an ETA and is resumable: if it stops during the
modifications step, `python -m secop.fetch --modificaciones` continues from the last batch.
An optional `SODA_APP_TOKEN` environment variable raises the API rate limit.

## CI

- Every push runs the offline tests (`pytest`, synthetic rows only).
- Every Monday the `refresh` job downloads fresh data, rebuilds the report and commits
  `REPORT.md` and `CLEANING-LOG.md` if they changed. The SQLite database is kept as a run
  artifact for 14 days.

## Known limits

- SECOP II only. Some bodies still publish part of their contracting in SECOP I, which is not included.
- Contract values are as registered at signing; the modifications dataset has no amount
  field, so the report counts how often contracts get additions, not how much they grow.
- The text classifier is rule-based. It reads Spanish descriptions written in many styles;
  the upper bound (`pct_max`) shows how much the answer depends on unclear rows.
- Recent contracts have had less time to be amended, so 2025's addition rate is a floor.
- Direct contracting is legal for many purposes (most of it here is professional and
  support services). High shares are a reason to look closer, not evidence of wrongdoing.

## License

MIT, see [LICENSE](LICENSE). Data: datos.gov.co open data.
