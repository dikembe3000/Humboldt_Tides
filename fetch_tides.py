#!/usr/bin/env python3
"""Save NOAA tide predictions for North Spit, Humboldt Bay to tides-data.json.

The tide calendar asks NOAA directly from the browser. If a browser blocks that
request, put this file's output next to index.html and the page uses it instead.

    python3 fetch_tides.py            # this year plus January of next year
    python3 fetch_tides.py 2027       # a given year plus January after it

Uses only the Python standard library. Run it from cron or a scheduled job
(once a month is plenty) and publish tides-data.json with the page.
"""
import json, sys, datetime, urllib.parse, urllib.request

STATION = "9418767"  # North Spit, Humboldt Bay
API = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"


def build_url(year):
    q = {
        "product": "predictions", "station": STATION, "interval": "hilo",
        "datum": "MLLW", "units": "english", "time_zone": "lst_ldt", "format": "json",
        "application": "humboldt_tide_calendar",
        "begin_date": f"{year - 1}1231", "end_date": f"{year + 1}0201",
    }
    return f"{API}?{urllib.parse.urlencode(q)}"


def fetch(year):
    with urllib.request.urlopen(build_url(year), timeout=60) as r:
        data = json.load(r)
    if "error" in data:
        raise SystemExit(f"NOAA error: {data['error'].get('message', data['error'])}")
    preds = data.get("predictions") or []
    if not preds:
        raise SystemExit("NOAA returned no predictions")
    return preds


def main(argv):
    year = int(argv[1]) if len(argv) > 1 else datetime.date.today().year
    preds = fetch(year)
    out = {"station": STATION, "fetched": datetime.date.today().isoformat(), "predictions": preds}
    with open("tides-data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"Saved {len(preds)} predictions ({preds[0]['t']} to {preds[-1]['t']}) to tides-data.json")


if __name__ == "__main__":
    main(sys.argv)
