# InfraNode German Cities Open-Data Snapshot

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20752355.svg)](https://doi.org/10.5281/zenodo.20752355)

Reproduzierbare, offen lizenzierte Datensätze über deutsche Städte, erzeugt aus
der öffentlichen [InfraNode-API](https://infranode.dev).

Eine Zeile je Stadt mit Stammdaten, Wetter, Luftqualität und Baustellen. Es
werden **ausschließlich Quellen mit offener Lizenz** übernommen (CC0, GeoNutzV,
Datenlizenz Deutschland Namensnennung 2.0). Quellen mit unklarer Lizenz
(OpenAQ) oder Share-Alike (OpenStreetMap/ODbL) sind bewusst ausgeschlossen,
damit der Datensatz ohne rechtliche Stolpersteine nachnutzbar ist.

## Beispiele & Feldreferenz

Im Ordner [`examples/`](examples/) liegen Einstiegshilfen für die zugrunde
liegende [InfraNode-API](https://infranode.dev):

| Datei | Inhalt |
| --- | --- |
| [`examples/infranode_pandas_intro.ipynb`](examples/infranode_pandas_intro.ipynb) | pandas-Tutorial: Envelope, eine Stadt abfragen, Querschnitt über alle Städte, mehrere Endpunkte joinen, Attribution mitführen |
| [`examples/DATA-DICTIONARY.md`](examples/DATA-DICTIONARY.md) | Feldreferenz aller Stadt-Endpunkte (`data.payload`-Struktur je Endpunkt, Quelle, Lizenz) |

Die API ist schlüssellos (kein API-Key), Rate-Limit 300 Requests/Minute pro IP.

## Erzeugen

```bash
uv run python collect.py            # alle Städte
uv run python collect.py --limit 5  # Test
```

Die Ausgabe landet in `out/`:

| Datei | Inhalt |
| --- | --- |
| `cities_snapshot.csv` / `.parquet` | die Daten |
| `datapackage.json` | Frictionless-Schema inkl. Quelle + Lizenz je Spalte |
| `LICENSES.md` | Quellen und Pflicht-Attribution |
| `CITATION.cff` | Zitierangabe |
| `README.md` | Snapshot-spezifische Beschreibung mit Zeitstempel |

Da die API Echtzeitwerte liefert, erzeugt jeder Lauf einen neuen Snapshot mit
eigenem Zeitstempel; Struktur und Methodik bleiben identisch.

## Lizenz

Die Daten unterliegen den Lizenzen ihrer jeweiligen Quellen (siehe
`out/LICENSES.md`). Der Code in diesem Repository steht unter der MIT-Lizenz.

## Quellen

- Wikidata (CC0) — Stammdaten
- Deutscher Wetterdienst, DWD (GeoNutzV) — Wetter
- Umweltbundesamt, UBA (dl-de/by-2.0) — Luftqualität
- Bundesanstalt für Straßenwesen / Autobahn GmbH (dl-de/by-2.0) — Baustellen
