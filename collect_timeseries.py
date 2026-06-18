"""Täglicher Sammel-Job für die Zeitreihe (Datensatz B).

Hängt pro Lauf eine Zeile je Stadt an data/timeseries.csv an: Datum, Stadt,
Wetter (DWD) und Luftqualität (UBA). Beide Quellen sind offen lizenziert
(GeoNutzV bzw. dl-de/by-2.0). Idempotent: ein bereits gesammeltes Datum wird
nicht erneut angehängt.

Aufruf (täglich per Scheduler):
  uv run python collect_timeseries.py
"""
from __future__ import annotations

import csv
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://infranode.dev/api/v1"
DATA = Path(__file__).parent / "data"
CSV = DATA / "timeseries.csv"
TIMEOUT = 20

ALLOWED_LICENSES = {"geonutzv", "dl_de_by_2_0"}

# Spaltenreihenfolge der Zeitreihe.
COLUMNS = [
    "date", "snapshot_utc", "slug", "name_de", "state",
    "weather_temperature_c", "weather_humidity", "weather_wind_speed", "weather_condition",
    "air_uba_pm10", "air_uba_no2", "air_uba_pm25", "air_uba_o3",
]


def get(session: requests.Session, url: str) -> dict | None:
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


def payload_if_open(data: dict | None) -> dict:
    """payload nur, wenn die Lizenz offen ist - sonst leeres dict."""
    if not data:
        return {}
    if (data.get("license_id") or "").lower() not in ALLOWED_LICENSES:
        return {}
    return data.get("payload") or {}


def already_collected(today: str) -> bool:
    if not CSV.exists():
        return False
    with CSV.open(encoding="utf-8") as f:
        return any(line.startswith(today + ",") for line in f)


def main() -> None:
    DATA.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    snapshot_utc = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    if already_collected(today):
        print(f"{today} bereits gesammelt - nichts zu tun.", file=sys.stderr)
        return

    session = requests.Session()
    session.headers["User-Agent"] = "infranode-cities-timeseries/0.1 (+https://infranode.dev)"

    cities = get(session, f"{BASE}/cities")
    if not isinstance(cities, list):
        sys.exit("Konnte /cities nicht laden - Abbruch.")

    new_file = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, restval="")
        if new_file:
            w.writeheader()
        for i, city in enumerate(cities, 1):
            slug = city["slug"]
            wx = payload_if_open(get(session, f"{BASE}/cities/{slug}/weather"))
            air = payload_if_open(get(session, f"{BASE}/cities/{slug}/air-uba"))
            w.writerow({
                "date": today,
                "snapshot_utc": snapshot_utc,
                "slug": slug,
                "name_de": city.get("name_de"),
                "state": city.get("state"),
                "weather_temperature_c": wx.get("temperature_c"),
                "weather_humidity": wx.get("humidity"),
                "weather_wind_speed": wx.get("wind_speed"),
                "weather_condition": wx.get("condition"),
                "air_uba_pm10": air.get("pm10"),
                "air_uba_no2": air.get("no2"),
                "air_uba_pm25": air.get("pm25"),
                "air_uba_o3": air.get("o3"),
            })
            print(f"[{i}/{len(cities)}] {slug}", file=sys.stderr)

    print(f"{today}: {len(cities)} Städte angehängt -> {CSV}", file=sys.stderr)


if __name__ == "__main__":
    main()
