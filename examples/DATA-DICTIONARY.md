# InfraNode API - Data Dictionary

Feldreferenz für die öffentliche, schlüssellose InfraNode-API 
(`https://infranode.dev/api/v1`). Jeder Stadt-Endpunkt hat die Form 
`/cities/{slug}/<endpunkt>`. `slug` ist der Stadt-Slug aus `/cities` 
(z.B. `berlin`, `koeln`, `muenchen`).

> Erzeugt aus echten Live-Antworten. Beispielwerte stammen i.d.R. aus 
> Berlin und dienen nur der Typ-Illustration; die realen Werte ändern 
> sich laufend (Echtzeit- bzw. periodisch aktualisierte Daten).

## Antwort-Envelope (immer gleich)

Jede erfolgreiche Antwort ist ein JSON-Objekt mit `data` und `meta`:

```jsonc
{
  "data": {                 // bei manchen Endpunkten eine Liste (s.u.)
    "city_slug": "berlin",
    "geo": {"lat": 52.52, "lon": 13.405},
    "observed_at": "...Z",   // Zeitpunkt der Messung/Erhebung (kann null sein)
    "retrieved_at": "...Z",  // Zeitpunkt des Abrufs durch InfraNode
    "source": "dwd",          // Datenquelle (Kürzel)
    "license_id": "geonutzv", // Lizenz-Kürzel (siehe /sources)
    "license_tier": "A",
    "ags": "11000000",        // Amtlicher Gemeindeschlüssel
    "wikidata_qid": "Q64",
    "attribution": {"text": "...", "license_url": "...", "modified": true},
    "payload": { ... },       // DIE EIGENTLICHEN FACHDATEN -> siehe unten
    "content_hash": "...", "record_id": "..."
  },
  "meta": {"correlation_id": "...", "source_status": "ok", "cache_status": "HIT"}
}
```

**Zugriff in Python:** `payload = requests.get(url).json()["data"]["payload"]`

**Container:** Die meisten Endpunkte liefern `data` als **Objekt** (ein 
Record, `data.payload`). Einige liefern `data` als **Liste** von Records 
(je Element ein eigener `payload`) - unten vermerkt.

**Statuscodes & Sonderfälle:**

| Fall | Bedeutung |
| --- | --- |
| `data` vorhanden, HTTP 200 | Daten verfügbar |
| `data: null`, `source_status: not_covered` | Stadt/Endpunkt nicht abgedeckt |
| `data: null`, `source_status: not_ingested` | abgedeckt, aber noch kein Snapshot |
| `data: null`, `source_status: disabled` | Quelle vorübergehend abgeschaltet |
| HTTP 400 `invalid_request` | Pflicht-Query-Parameter fehlt (z.B. `pois`) |
| HTTP 404 | Stadt-Slug unbekannt |

**Rate-Limit:** 300 Requests/Minute pro IP, schlüssellos. 
**Attribution:** Bei Weiterverwendung das Feld `attribution.text` je Quelle nennen.

---

## Stammdaten & Geografie

### `GET /cities/{slug}/base`

- Quelle `wikidata` | Lizenz `cc0` | Container: objekt
- Attribution: Wikidata

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "city_base" |
| `population` | int | z.B. 3782202 |
| `area_km2` | float | z.B. 891.12 |

### `GET /cities/{slug}/geo`

- Quelle `bkg` | Lizenz `dl_de_by_2_0` | Container: liste (1 Einträge im Beispiel, je Zeile = ein Record)
- Attribution: (c) GeoBasis-DE / BKG (2026)

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "admin_boundary" |
| `ags` | string | z.B. "11000000" |
| `gen_name` | string | z.B. "Berlin" |
| `area_km2` | float | z.B. 893.0228735847171 |
| `reference_year` | int | z.B. 2026 |

### `GET /cities/{slug}/demographics`

- Quelle `wikidata` | Lizenz `cc0` | Container: objekt
- Attribution: Wikidata (Einwohnerzahl)

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "demographics" |
| `population` | int | z.B. 3782202 |
| `households` | null | optional |
| `buildings` | null | optional |
| `rent_avg` | null | optional |
| `reference_year` | null | optional |
| `series` | array | leer im Beispiel |

### `GET /cities/{slug}/indicators`

- Quelle `inkar` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Bundesinstitut für Bau-, Stadt- und Raumforschung (BBSR), INKAR

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "indicators" |
| `indicator_count` | int | z.B. 69 |
| `indicators` | array<object> | len=69 |

---

## Wetter & Umwelt

### `GET /cities/{slug}/weather`

- Quelle `dwd` | Lizenz `geonutzv` | Container: objekt
- Attribution: Datenbasis: Deutscher Wetterdienst, eigene Elemente ergänzt

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "weather" |
| `station_id` | string | z.B. "00433" |
| `temperature_c` | float | z.B. 33.5 |
| `humidity` | float | z.B. 34.0 |
| `wind_speed` | null | optional |
| `condition` | string | z.B. "dry" |

### `GET /cities/{slug}/weather-warnings`

- Quelle `dwd_warnings` | Lizenz `geonutzv` | Container: objekt
- Attribution: Datenbasis: Deutscher Wetterdienst

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "weather_warning" |
| `count` | int | z.B. 3 |
| `max_level` | int | z.B. 51 |
| `warnings` | array<object> | len=3 |

### `GET /cities/{slug}/air-uba`

- Quelle `uba` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Umweltbundesamt

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "air_quality" |
| `station_id` | string | z.B. "180" |
| `pm10` | null | optional |
| `no2` | null | optional |
| `pm25` | null | optional |
| `o3` | null | optional |
| `so2` | null | optional |

### `GET /cities/{slug}/pollen-uv`

- Quelle `dwd_pollen` | Lizenz `geonutzv` | Container: objekt
- Attribution: Datenbasis: Deutscher Wetterdienst, eigene Elemente ergänzt

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "pollen_uv" |
| `region_id` | int | z.B. 50 |
| `region_name` | string | z.B. "Brandenburg und Berlin" |
| `pollen` | object {Beifuss, Roggen, Birke, Ambrosia, Hasel, Esche, Erle, Graeser} |  |
| `uv_index` | null | optional |

### `GET /cities/{slug}/water-level`

- Quelle `pegelonline` | Lizenz `dl_de_zero_2_0` | Container: objekt
- Attribution: PEGELONLINE / WSV

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "water_level" |
| `station` | string | z.B. "BERLIN-MÜHLENDAMM UP" |
| `water` | string | z.B. "SPREE-ODER-WASSERSTRASSE" |
| `value` | float | z.B. 273.0 |
| `unit` | string | z.B. "cm" |

### `GET /cities/{slug}/flood`

- Quelle `hochwasser` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Datenquelle: www.hochwasserzentralen.de, Stand: Heute, 15:15 Uhr

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "flood_warning" |
| `warnings` | array<object> | len=1 |
| `stand` | string | z.B. "Heute, 15:15 Uhr" |

---

## Wirtschaft & amtliche Statistik

### `GET /cities/{slug}/unemployment`

- Quelle `genesis` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Statistisches Bundesamt (Destatis) / Regionalstatistik

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "regional_stat" |
| `dataset` | string | z.B. "unemployment" |
| `reference_year` | int | z.B. 2025 |
| `region_name` | string | z.B. "Berlin, kreisfreie Stadt" |
| `values` | object {arbeitslose, arbeitslosenquote} |  |

### `GET /cities/{slug}/tourism`

- Quelle `genesis` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Statistisches Bundesamt (Destatis) / Regionalstatistik

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "regional_stat" |
| `dataset` | string | z.B. "tourism" |
| `reference_year` | int | z.B. 2017 |
| `region_name` | string | z.B. "Berlin, kreisfreie Stadt" |
| `values` | object {uebernachtungen, ankuenfte} |  |

### `GET /cities/{slug}/construction`

- Quelle `genesis` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Statistisches Bundesamt (Destatis) / Regionalstatistik

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "regional_stat" |
| `dataset` | string | z.B. "construction" |
| `reference_year` | int | z.B. 2024 |
| `region_name` | string | z.B. "Berlin, kreisfreie Stadt" |
| `values` | object {wohngebaeude, wohnungen} |  |

### `GET /cities/{slug}/vehicle-registrations`

- Quelle `kba` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Kraftfahrt-Bundesamt (KBA)

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "vehicle_registration" |
| `pkw_total` | int | z.B. 1220211 |
| `electric_share` | float | z.B. 7.0 |
| `bev_share` | float | z.B. 4.2 |
| `plugin_hybrid_share` | float | z.B. 2.7 |
| `bev_estimated` | int | z.B. 51249 |
| `district` | string | z.B. "Berlin" |
| `district_key` | string | z.B. "11000" |
| `reference_period` | string | z.B. "2026.04" |

### `GET /cities/{slug}/accidents`

- Quelle `unfallatlas` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Statistische Ämter des Bundes und der Länder, Unfallatlas
- Hinweis: data=null: not_ingested

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "accident" |
| `reference_year` | int | z.B. 2024 |
| `total` | int | z.B. 4661 |
| `fatal` | int | z.B. 17 |
| `serious` | int | z.B. 582 |
| `light` | int | z.B. 4062 |
| `with_bicycle` | int | z.B. 1913 |
| `with_pedestrian` | int | z.B. 581 |
| `with_car` | int | z.B. 3235 |
| `with_motorcycle` | int | z.B. 527 |
| `district_key` | string | z.B. "05315" |

### `GET /cities/{slug}/land-values`

- Quelle `boris` | Lizenz `dl_de_zero_2_0` | Container: objekt
- Attribution: Geoportal Berlin / Bodenrichtwerte

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "land_values" |
| `brw_median_eur_m2` | float | z.B. 600.0 |
| `brw_min_eur_m2` | float | z.B. 90.0 |
| `brw_max_eur_m2` | float | z.B. 60000.0 |
| `zone_count` | int | z.B. 1184 |
| `stichtag` | string | z.B. "2026-01-01" |
| `bbox_radius_deg` | float | z.B. 0.2864 |

---

## Energie

### `GET /cities/{slug}/energy`

- Quelle `mastr` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Bundesnetzagentur - Marktstammdatenregister

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "energy_asset" |
| `count` | int | z.B. 91803 |
| `by_type` | object {biogas, pv, speicher, wind} |  |
| `assets` | array<object> | len=91803 |

### `GET /cities/{slug}/power-load`

- Quelle `smard` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Bundesnetzagentur | SMARD.de

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "power" |
| `measure` | string | z.B. "load" |
| `value` | float | z.B. 279517.78 |
| `unit` | string | z.B. "MWh" |
| `region` | string | z.B. "50Hertz" |
| `series_date` | string | z.B. "2026-06-17" |

### `GET /cities/{slug}/power-price`

- Quelle `smard` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Bundesnetzagentur | SMARD.de

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "power" |
| `measure` | string | z.B. "price" |
| `value` | float | z.B. 108.18 |
| `unit` | string | z.B. "EUR/MWh" |
| `region` | string | z.B. "DE" |
| `series_date` | string | z.B. "2026-06-18" |

### `GET /cities/{slug}/charging`

- Quelle `bnetza` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Bundesnetzagentur.de

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "charging_station" |
| `count` | int | z.B. 4896 |
| `stations` | array<object> | len=4896 |

---

## Mobilität & Verkehr

### `GET /cities/{slug}/traffic`

- Quelle `autobahn` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Bundesanstalt für Straßenwesen (BASt) / Autobahn GmbH

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "traffic_event" |
| `station_id` | null | optional |
| `roadworks` | array<object> | len=59 |
| `warnings` | array<object> | len=14 |

### `GET /cities/{slug}/road-events`

- Quelle `berlin_viz` | Lizenz `dl_de_by_2_0` | Container: objekt
- Attribution: Verkehrsinformationszentrale Berlin (VIZ)

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "road_event" |
| `city_source` | string | z.B. "berlin_viz" |
| `events` | array<object> | len=225 |

### `GET /cities/{slug}/fuel-prices`

- Quelle `tankerkoenig` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Tankerkoenig (creativecommons.tankerkoenig.de), MTS-K

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "fuel_price" |
| `radius_km` | float | z.B. 5.0 |
| `station_count` | int | z.B. 35 |
| `open_count` | int | z.B. 35 |
| `avg_e5` | float | z.B. 1.852 |
| `avg_e10` | float | z.B. 1.793 |
| `avg_diesel` | float | z.B. 1.697 |
| `min_e5` | float | z.B. 1.819 |
| `min_e10` | float | z.B. 1.759 |
| `min_diesel` | float | z.B. 1.679 |
| `stations` | array<object> | len=35 |

### `GET /cities/{slug}/sharing`

- Quelle `gbfs` | Lizenz `cc0` | Container: objekt
- Attribution: nextbike GmbH / GBFS (CC0)

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "sharing" |
| `radius_km` | float | z.B. 15.0 |
| `vehicles_available` | int | z.B. 6792 |
| `free_floating_available` | int | z.B. 4732 |
| `docked_available` | int | z.B. 2060 |
| `station_count` | int | z.B. 1040 |
| `providers` | array<object> | len=1 |

### `GET /cities/{slug}/transit`

- Quelle `delfi` | Lizenz `cc_by_4_0` | Container: liste (9429 Einträge im Beispiel, je Zeile = ein Record)
- Attribution: DELFI e.V.

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "transit_stop" |
| `stop_id` | string | z.B. "de:11000:900003101::6" |
| `stop_name` | string | z.B. "U Hansaplatz (Berlin)" |
| `location_type` | int | z.B. 0 |
| `parent_station` | null | optional |
| `platform_code` | null | optional |
| `wheelchair_boarding` | int | z.B. 0 |

### `GET /cities/{slug}/station-departures`

- Quelle `db_timetables` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Deutsche Bahn AG

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "station_departures" |
| `departure_count` | int | z.B. 40 |
| `long_distance_count` | int | z.B. 7 |
| `departures` | array<object> | len=40 |

### `GET /cities/{slug}/station-arrivals`

- Quelle `db_timetables` | Lizenz `cc_by_4_0` | Container: objekt
- Attribution: Deutsche Bahn AG

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "station_arrivals" |
| `arrival_count` | int | z.B. 40 |
| `long_distance_count` | int | z.B. 8 |
| `arrivals` | array<object> | len=40 |

---

## Gesellschaft & Sonstiges

### `GET /cities/{slug}/events`

- Quelle `destination_one` | Lizenz `unknown` | Container: objekt
- Attribution: destination.one

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "event" |
| `city_source` | string | z.B. "destination_one" |
| `events` | array<object> | len=1 |

### `GET /cities/{slug}/pois`

Pflicht-Query `?type=` (z.B. `pharmacy`, `supermarket`, `school`).

- Quelle `osm` | Lizenz `odbl` | Container: objekt
- Attribution: © OpenStreetMap contributors

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "poi" |
| `poi_type` | string | z.B. "pharmacy" |
| `count` | int | z.B. 200 |
| `items` | array<object> | len=200 |

### `GET /cities/{slug}/election`

- Quelle `bundeswahl` | Lizenz `dl_de_by_2_0` | Container: liste (1 Einträge im Beispiel, je Zeile = ein Record)
- Attribution: Die Bundeswahlleiterin, Granularitaet: Wahlkreis/Kreis, Stadt teilweise

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "election_result" |
| `election` | string | z.B. "Bundestagswahl 23.02.2025" |
| `granularity` | string | z.B. "teilweise" |
| `area_name` | string | z.B. "Berlin" |
| `turnout` | string | z.B. "80,308897" |
| `results` | array<object> | len=24 |

### `GET /cities/{slug}/holidays`

- Quelle `feiertage` | Lizenz `cc0` | Container: objekt
- Attribution: Feiertage/Schulferien (gemeinfreie Fakten, gegen KMK validiert)

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "holiday" |
| `state` | string | z.B. "BE" |
| `year` | int | z.B. 2026 |
| `holidays` | array<object> | len=10 |
| `school_holidays` | array<object> | len=5 |

### `GET /cities/{slug}/health`

- Container: composite-objekt

| `payload`-Feld | Typ | Beispiel |
| --- | --- | --- |
| `hospital` | null | optional |
| `icu_capacity` | Liste von Records (je `payload`) | s. verschachtelte Tabelle |

**`icu_capacity[]` -> je Element `payload`:**

| Feld | Typ | Beispiel |
| --- | --- | --- |
| `kind` | string | z.B. "icu_capacity" |
| `kreis_id` | string | z.B. "11000" |
| `kreis_name` | string | z.B. "SK Berlin" |
| `beds_free` | int | z.B. 399 |
| `beds_occupied` | int | z.B. 1050 |
| `hospitals` | array | leer im Beispiel |
| `datum` | string | z.B. "2020-04-24" |

---

## Veraltete / abgeschaltete Endpunkte

- `GET /cities/{slug}/air` - Alias von `air-uba` (deprecated, nutze air-uba).
- `GET /cities/{slug}/webcams` - deprecated, derzeit `not_covered` (keine Daten).
- `GET /cities/{slug}/icu-live` - derzeit `disabled` (Quelle abgeschaltet).

## Weitere Endpunkte (kein `payload`-Envelope)

- `GET /cities` - Liste aller abgedeckten Städte (Stammdaten je Stadt).
- `GET /cities/{slug}` - Stammdaten-Objekt einer Stadt (kein `payload`).
- `GET /sources` - alle Quellen mit Lizenz + Pflicht-Attribution.
- `GET /compare` - Vergleich mehrerer Städte/Metriken.

Vollständige, maschinenlesbare Spezifikation: 
`https://infranode.dev/api/v1/openapi.yaml`.
