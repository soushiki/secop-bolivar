"""Download the raw data from datos.gov.co (Socrata SODA API, no key needed).

Contracts: Bolívar only, signed in the configured window, selected columns.
Modifications: the API cannot join datasets, so the Bolívar contract ids are
sent in batches (`id_contrato in (...)`) and every modification row of every
type comes back. The "Adicion en el valor" label alone misses most additions
(they are often filed as "Modificacion General"), so clean.py classifies them
from the description text.
"""
from __future__ import annotations

import csv
import os
import sys
import time

import requests

from . import config


def _get(dataset: str, params: dict, tries: int = 4) -> list[dict]:
    headers = {}
    token = os.environ.get("SODA_APP_TOKEN")  # optional, raises the rate limit
    if token:
        headers["X-App-Token"] = token
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(
                config.BASE_URL + dataset + ".json",
                params=params,
                headers=headers,
                timeout=300,
            )
            r.raise_for_status()
            return r.json()
        except requests.RequestException as exc:
            if attempt == tries:
                raise
            wait = 10 * attempt
            print(f"  retry {attempt}/{tries - 1} in {wait}s: {exc}", flush=True)
            time.sleep(wait)
    return []  # unreachable


def fetch_all(dataset: str, select: list[str], where: str, out_name: str) -> int:
    config.RAW.mkdir(parents=True, exist_ok=True)
    total = int(_get(dataset, {"$select": "count(*) as n", "$where": where})[0]["n"])
    print(f"{out_name}: {total} rows to download", flush=True)
    path = config.RAW / out_name
    done = 0
    start = time.time()
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=select)
        writer.writeheader()
        while done < total:
            rows = _get(
                dataset,
                {
                    "$select": ",".join(select),
                    "$where": where,
                    "$order": ":id",
                    "$limit": config.PAGE,
                    "$offset": done,
                },
            )
            if not rows:
                break
            for row in rows:
                writer.writerow({c: row.get(c, "") for c in select})
            done += len(rows)
            rate = done / max(time.time() - start, 1e-6)
            eta = (total - done) / rate if rate else 0
            print(f"  {done}/{total}  ~{eta:.0f}s left", flush=True)
    if done != total:
        print(f"WARNING: expected {total}, got {done}", file=sys.stderr)
    return done


def fetch_modificaciones(ids: list[str], out_name: str = "adiciones.csv") -> int:
    """Every modification row for the given contract ids, in batches.

    Resumable: finished batches are listed in a .done file next to the CSV, so a
    stopped run continues with the same command.
    """
    path = config.RAW / out_name
    done_path = path.with_suffix(".done")
    done = set(done_path.read_text().split()) if done_path.exists() and path.exists() else set()
    mode = "a" if done else "w"
    batches = [ids[i:i + config.ID_BATCH] for i in range(0, len(ids), config.ID_BATCH)]
    print(f"{out_name}: modifications for {len(ids)} contracts in {len(batches)} batches"
          + (f", {len(done)} already done" if done else ""), flush=True)
    n_rows, start, new = 0, time.time(), 0
    with path.open(mode, newline="", encoding="utf-8") as fh, done_path.open(mode) as dfh:
        writer = csv.DictWriter(fh, fieldnames=config.ADICION_COLS)
        if mode == "w":
            writer.writeheader()
        for b, batch in enumerate(batches):
            if str(b) in done:
                continue
            where = "id_contrato in (" + ",".join(f"'{x}'" for x in batch) + ")"
            offset = 0
            while True:
                rows = _get(config.ADICIONES, {"$select": ",".join(config.ADICION_COLS),
                                               "$where": where, "$order": ":id",
                                               "$limit": config.PAGE, "$offset": offset})
                for row in rows:
                    writer.writerow({c: row.get(c, "") for c in config.ADICION_COLS})
                n_rows += len(rows)
                if len(rows) < config.PAGE:
                    break
                offset += config.PAGE
            fh.flush()
            dfh.write(f"{b}\n")
            dfh.flush()
            new += 1
            left = len(batches) - len(done) - new
            if new % 20 == 0 or left == 0:
                eta = (time.time() - start) / new * left
                print(f"  batch {b + 1}/{len(batches)}  rows {n_rows}  ~{eta:.0f}s left",
                      flush=True)
    return n_rows


def main() -> None:
    w_contratos = (
        f"departamento='{config.DEPARTAMENTO}' AND fecha_de_firma between "
        f"'{config.FIRMA_DESDE}' and '{config.FIRMA_HASTA}'"
    )
    fetch_all(config.CONTRATOS, config.CONTRATO_COLS, w_contratos, "contratos.csv")
    with (config.RAW / "contratos.csv").open(encoding="utf-8") as fh:
        ids = [r["id_contrato"] for r in csv.DictReader(fh) if r["id_contrato"]]
    # A fresh contract list means fresh batches: drop the old resume marker.
    (config.RAW / "adiciones.done").unlink(missing_ok=True)
    fetch_modificaciones(ids)


def main_modificaciones_only() -> None:
    """Resume or redo only the modifications step, from contratos.csv on disk."""
    with (config.RAW / "contratos.csv").open(encoding="utf-8") as fh:
        ids = [r["id_contrato"] for r in csv.DictReader(fh) if r["id_contrato"]]
    fetch_modificaciones(ids)


if __name__ == "__main__":
    if "--modificaciones" in sys.argv:
        main_modificaciones_only()
    else:
        main()
