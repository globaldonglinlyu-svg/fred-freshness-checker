#!/usr/bin/env python3
"""Report the latest nonmissing observation in each public FRED series."""
import argparse
import csv
from datetime import date
import hashlib
from io import StringIO
import json
import re
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

FRED = "https://fred.stlouisfed.org"

def summarize(series, payload, max_age, today):
    reader = csv.DictReader(StringIO(payload.decode("utf-8-sig")))
    if reader.fieldnames != ["observation_date", series]:
        raise ValueError("Unexpected FRED CSV header")
    dates = [
        date.fromisoformat(row["observation_date"])
        for row in reader
        if (row.get(series) or "").strip() not in {"", "."}
    ]
    if not dates:
        raise ValueError("No nonmissing observations")
    latest = max(dates)
    age = (today - latest).days
    return {
        "series": series, "source": f"{FRED}/series/{series}",
        "latest_observation_date": latest.isoformat(), "age_days": age,
        "stale": age > max_age, "sha256": hashlib.sha256(payload).hexdigest(),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", nargs="+", help="FRED series IDs, for example FEDFUNDS")
    parser.add_argument("--max-age", type=int, default=60, help="Age limit in calendar days (default: 60)")
    args = parser.parse_args()
    if args.max_age < 0 or any(not re.fullmatch(r"[A-Z0-9_]{1,64}", item.upper()) for item in args.series):
        parser.error("Use a nonnegative age and valid FRED series IDs")
    results = []
    for series in dict.fromkeys(item.upper() for item in args.series):
        try:
            with urlopen(f"{FRED}/graph/fredgraph.csv?{urlencode({'id': series})}", timeout=15) as response:
                data = response.read(10_000_001)
            if len(data) > 10_000_000:
                raise ValueError("CSV exceeds 10 MB")
            results.append(summarize(series, data, args.max_age, date.today()))
        except (OSError, ValueError) as exc:
            results.append({"series": series, "error": str(exc)})
    print(json.dumps(results, indent=2))
    return 2 if any("error" in row for row in results) else int(any(row["stale"] for row in results))

if __name__ == "__main__":
    sys.exit(main())
