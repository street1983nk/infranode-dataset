"""Sammelt einen reproduzierbaren Open-Data-Snapshot deutscher Staedte aus der
oeffentlichen InfraNode-API (https://infranode.dev).

Datensatz A: Querschnitt zu einem Zeitpunkt, eine Zeile je Stadt. Es werden NUR
Felder aus Quellen mit klar offener Lizenz uebernommen (cc0, geonutzv,
dl_de_by_2_0, cc-by*). Quellen mit unklarer (openaq) oder Share-Alike-Lizenz
(OSM/odbl) werden bewusst ausgelassen, damit der Datensatz ohne rechtliche
Stolpersteine auf Zenodo/Hugging Face nachnutzbar ist.

Pro Lauf entstehen:
  out/cities_snapshot.csv
  out/cities_snapshot.parquet
  out/datapackage.json     (Frictionless, mit Feld-Provenienz)
  out/LICENSES.md          (Quellen + Attribution aus /sources)
  out/CITATION.cff
  out/README.md

Aufruf:
  uv run python collect.py                # alle Staedte
  uv run python collect.py --limit 5      # Test mit 5 Staedten
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://infranode.dev/api/v1"
OUT = Path(__file__).parent / "out"

# Lizenzen, die fuer Datensatz A als offen + redistributierbar gelten.
# openaq=unknown und overpass/OSM=odbl (Share-Alike) sind bewusst NICHT dabei.
ALLOWED_LICENSES = {
    "cc0",
    "geonutzv",
    "dl_de_by_2_0",
    "cc-by-4.0",
    "cc-by-3.0",
    "cc-by-2.0",
}

# Endpunkte fuer Datensatz A. Je Endpunkt: welche skalaren payload-Felder
# uebernommen werden und welche Listen-Felder als *_count gezaehlt werden.
ENDPOINTS = [
    {"path": "base", "scalars": ["population", "area_km2"], "counts": []},
    {"path": "weather", "scalars": ["temperature_c", "humidity", "wind_speed", "condition"], "counts": []},
    {"path": "air-uba", "scalars": ["pm10", "no2", "pm25", "o3"], "counts": []},
    {"path": "traffic", "scalars": [], "counts": ["roadworks"]},
]

TIMEOUT = 20


def get(session: requests.Session, url: str) -> dict | None:
    """GET mit kleinem Retry. Gibt das 'data'-Objekt zurueck oder None."""
    for attempt in range(3):
        try:
            r = session.get(url, timeout=TIMEOUT)
            if r.status_code == 200:
                return r.json().get("data")
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(1.5 * (attempt + 1))
    return None


def fetch_cities(session: requests.Session) -> list[dict]:
    data = get(session, f"{BASE}/cities")
    if not isinstance(data, list):
        sys.exit("Konnte /cities nicht laden - Abbruch.")
    return data


def fetch_sources(session: requests.Session) -> list[dict]:
    data = get(session, f"{BASE}/sources")
    return data if isinstance(data, list) else []


def collect_row(session: requests.Session, city: dict) -> tuple[dict, dict]:
    """Liefert (zeile, provenienz). provenienz: spalte -> (source, license_id)."""
    slug = city["slug"]
    geo = city.get("geo") or {}
    row: dict = {
        "slug": slug,
        "name_de": city.get("name_de"),
        "state": city.get("state"),
        "ags": city.get("ags"),
        "wikidata_qid": city.get("qid"),
        "lat": geo.get("lat"),
        "lon": geo.get("lon"),
        "coverage": city.get("coverage"),
    }
    prov: dict = {k: ("wikidata", "cc0") for k in row}

    for ep in ENDPOINTS:
        data = get(session, f"{BASE}/cities/{slug}/{ep['path']}")
        if not data:
            continue
        lic = (data.get("license_id") or "").lower()
        src = data.get("source")
        if lic not in ALLOWED_LICENSES:
            # Quelle mit unklarer/Share-Alike-Lizenz -> bewusst auslassen.
            continue
        payload = data.get("payload") or {}
        prefix = ep["path"].replace("-", "_")
        for field in ep["scalars"]:
            val = payload.get(field)
            if val is not None:
                col = f"{prefix}_{field}"
                row[col] = val
                prov[col] = (src, lic)
        for field in ep["counts"]:
            seq = payload.get(field)
            if isinstance(seq, list):
                col = f"{prefix}_{field}_count"
                row[col] = len(seq)
                prov[col] = (src, lic)
    return row, prov


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="nur N Staedte (Test)")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    snapshot_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    session = requests.Session()
    session.headers["User-Agent"] = "infranode-cities-snapshot/0.1 (+https://infranode.dev)"

    cities = fetch_cities(session)
    if args.limit:
        cities = cities[: args.limit]
    sources = fetch_sources(session)

    rows: list[dict] = []
    prov_all: dict = {}
    for i, city in enumerate(cities, 1):
        row, prov = collect_row(session, city)
        rows.append(row)
        prov_all.update(prov)
        print(f"[{i}/{len(cities)}] {row['slug']}: {len(row)} Felder", file=sys.stderr)

    # Stabile Spaltenreihenfolge: Stammdaten zuerst, Rest alphabetisch.
    lead = ["slug", "name_de", "state", "ags", "wikidata_qid", "lat", "lon", "coverage"]
    extra = sorted({k for r in rows for k in r} - set(lead))
    columns = lead + extra

    _write_csv(rows, columns)
    _write_parquet(rows, columns)
    _write_datapackage(columns, prov_all, snapshot_utc, len(rows))
    _write_licenses(sources)
    _write_citation(snapshot_utc)
    _write_readme(snapshot_utc, len(rows), columns, prov_all)
    print(f"\nFertig: {len(rows)} Staedte, {len(columns)} Spalten -> {OUT}", file=sys.stderr)


def _write_csv(rows: list[dict], columns: list[str]) -> None:
    with (OUT / "cities_snapshot.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns, restval="")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})


def _write_parquet(rows: list[dict], columns: list[str]) -> None:
    try:
        import pandas as pd
    except ImportError:
        print("pandas fehlt - Parquet uebersprungen.", file=sys.stderr)
        return
    df = pd.DataFrame([{c: r.get(c) for c in columns} for r in rows], columns=columns)
    df.to_parquet(OUT / "cities_snapshot.parquet", index=False)


def _write_datapackage(columns, prov, snapshot_utc, n_rows) -> None:
    fields = []
    for c in columns:
        src, lic = prov.get(c, (None, None))
        fields.append({"name": c, "source": src, "license": lic})
    pkg = {
        "name": "infranode-german-cities-snapshot",
        "title": "InfraNode German Cities Snapshot",
        "description": (
            "Querschnitt offener Infrastruktur-/Umweltdaten fuer deutsche Staedte, "
            f"abgerufen aus der InfraNode-API am {snapshot_utc}. Nur offene Lizenzen."
        ),
        "created": snapshot_utc,
        "homepage": "https://infranode.dev",
        "licenses": [{"name": "mixed-open", "title": "Siehe LICENSES.md (cc0, geonutzv, dl-de/by-2-0)"}],
        "resources": [
            {
                "name": "cities_snapshot",
                "path": "cities_snapshot.csv",
                "format": "csv",
                "mediatype": "text/csv",
                "profile": "tabular-data-resource",
                "rowCount": n_rows,
                "schema": {"fields": fields},
            }
        ],
    }
    (OUT / "datapackage.json").write_text(json.dumps(pkg, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_licenses(sources: list[dict]) -> None:
    lines = [
        "# Quellen und Lizenzen",
        "",
        "Dieser Datensatz kombiniert offene Datenquellen. Jede Spalte ist in "
        "`datapackage.json` ihrer Quelle und Lizenz zugeordnet. Verwendete Quellen:",
        "",
    ]
    seen = set()
    for s in sources:
        src = s.get("source")
        if src in seen:
            continue
        seen.add(src)
        lines.append(f"- **{src}** - Lizenz `{s.get('license')}`, Attribution: {s.get('attribution')}")
    lines += [
        "",
        "## Namensnennung (Pflicht)",
        "- Deutscher Wetterdienst (DWD), GeoNutzV - Wetter",
        "- Umweltbundesamt (UBA), Datenlizenz Deutschland Namensnennung 2.0 - Luftqualitaet",
        "- Bundesanstalt fuer Strassenwesen / Autobahn GmbH, dl-de/by-2-0 - Baustellen",
        "- Wikidata, CC0 - Stammdaten",
        "",
        "Quellen mit unklarer Lizenz (OpenAQ) oder Share-Alike (OpenStreetMap/ODbL) "
        "wurden in diesem Datensatz bewusst ausgelassen.",
    ]
    (OUT / "LICENSES.md").write_text("\n".join(lines), encoding="utf-8")


def _write_citation(snapshot_utc: str) -> None:
    cff = f"""cff-version: 1.2.0
title: "InfraNode German Cities Snapshot"
message: "Wenn Sie diesen Datensatz verwenden, zitieren Sie ihn bitte wie folgt."
type: dataset
authors:
  - family-names: Cherif
    given-names: Khaled
date-released: "{snapshot_utc[:10]}"
url: "https://infranode.dev"
abstract: >-
  Reproduzierbarer Querschnitt offener Infrastruktur- und Umweltdaten fuer
  deutsche Staedte (Stammdaten, Wetter, Luftqualitaet, Baustellen), abgerufen
  aus der InfraNode-API. Nur offene Lizenzen (CC0, GeoNutzV, dl-de/by-2-0).
keywords:
  - open data
  - germany
  - cities
  - air quality
  - weather
"""
    (OUT / "CITATION.cff").write_text(cff, encoding="utf-8")


def _write_readme(snapshot_utc, n_rows, columns, prov) -> None:
    col_table = "\n".join(
        f"| `{c}` | {prov.get(c, (None, None))[0] or ''} | `{prov.get(c, (None, None))[1] or ''}` |"
        for c in columns
    )
    txt = f"""# InfraNode German Cities Snapshot

Reproduzierbarer Querschnitt offener Daten fuer **{n_rows} deutsche Staedte**,
abgerufen aus der [InfraNode-API](https://infranode.dev) am **{snapshot_utc}**.

Eine Zeile je Stadt. Es wurden ausschliesslich Quellen mit offener Lizenz
(CC0, GeoNutzV, dl-de/by-2-0) uebernommen. Details in `LICENSES.md`.

## Dateien
- `cities_snapshot.csv` / `cities_snapshot.parquet` - die Daten
- `datapackage.json` - Frictionless-Schema inkl. Quelle+Lizenz je Spalte
- `LICENSES.md` - Quellen und Pflicht-Attribution
- `CITATION.cff` - Zitierangabe

## Reproduktion
```bash
uv run python collect.py
```
Da die API Echtzeitwerte liefert, ergibt jeder Lauf einen neuen Snapshot mit
eigenem Zeitstempel; Struktur und Methodik bleiben identisch.

## Spalten
| Spalte | Quelle | Lizenz |
| --- | --- | --- |
{col_table}
"""
    (OUT / "README.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
