# InfraNode German Cities Snapshot

Reproduzierbarer Querschnitt offener Daten fuer **84 deutsche Staedte**,
abgerufen aus der [InfraNode-API](https://infranode.dev) am **2026-06-18T18:57:29Z**.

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
| `slug` | wikidata | `cc0` |
| `name_de` | wikidata | `cc0` |
| `state` | wikidata | `cc0` |
| `ags` | wikidata | `cc0` |
| `wikidata_qid` | wikidata | `cc0` |
| `lat` | wikidata | `cc0` |
| `lon` | wikidata | `cc0` |
| `coverage` | wikidata | `cc0` |
| `air_uba_no2` | uba | `dl_de_by_2_0` |
| `air_uba_pm10` | uba | `dl_de_by_2_0` |
| `air_uba_pm25` | uba | `dl_de_by_2_0` |
| `base_area_km2` | wikidata | `cc0` |
| `base_population` | wikidata | `cc0` |
| `traffic_roadworks_count` | autobahn | `dl_de_by_2_0` |
| `weather_condition` | dwd | `geonutzv` |
| `weather_humidity` | dwd | `geonutzv` |
| `weather_temperature_c` | dwd | `geonutzv` |
