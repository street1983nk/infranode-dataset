---
license: other
license_name: mixed-open-data
license_link: https://github.com/street1983nk/infranode-dataset/blob/master/out/LICENSES.md
language:
  - de
pretty_name: InfraNode German Cities Open-Data Snapshot
tags:
  - germany
  - open-data
  - cities
  - air-quality
  - weather
  - geospatial
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files: cities_snapshot.csv
---

# InfraNode German Cities Open-Data Snapshot

Ein reproduzierbarer, offen lizenzierter Querschnitt von Infrastruktur- und
Umweltdaten für 84+ deutsche Städte, erzeugt aus der öffentlichen
[InfraNode-API](https://infranode.dev). Eine Zeile je Stadt.

## Inhalt

| Bereich | Felder | Quelle |
| --- | --- | --- |
| Stammdaten | `slug`, `name_de`, `state`, `ags`, `wikidata_qid`, `lat`, `lon`, `base_population`, `base_area_km2` | Wikidata (CC0) |
| Wetter | `weather_temperature_c`, `weather_humidity`, `weather_condition` | DWD (GeoNutzV) |
| Luftqualität | `air_uba_pm10`, `air_uba_pm25`, `air_uba_no2`, `air_uba_o3` | Umweltbundesamt (dl-de/by-2.0) |
| Verkehr | `traffic_roadworks_count` | Autobahn GmbH / BASt (dl-de/by-2.0) |

Es wurden ausschließlich Quellen mit offener Lizenz übernommen. Quellen mit
unklarer Lizenz (OpenAQ) oder Share-Alike (OpenStreetMap/ODbL) sind bewusst
ausgeschlossen.

## Lizenz und Namensnennung

Mischung offener Lizenzen, je Spalte dokumentiert. Pflicht-Namensnennung:

- Wikidata (CC0)
- Deutscher Wetterdienst, DWD (GeoNutzV)
- Umweltbundesamt, UBA (dl-de/by-2.0)
- Bundesanstalt für Straßenwesen / Autobahn GmbH (dl-de/by-2.0)

## Reproduktion und Code

Code, Sammel-Skript und eine täglich wachsende Zeitreihe:
https://github.com/street1983nk/infranode-dataset

## Zitation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20752355.svg)](https://doi.org/10.5281/zenodo.20752355)

> Cherif, K. (2026). InfraNode German Cities Open-Data Snapshot. Zenodo.
> https://doi.org/10.5281/zenodo.20752355
