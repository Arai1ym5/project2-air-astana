"""Step 1: download the raw weather data (real, public).

Source: NOAA Global Hourly (Integrated Surface Database), station 36872099999
= Almaty International Airport (ICAO: UAAA), METAR reports every 30 minutes.
Public bucket on AWS Open Data, no login:
https://noaa-global-hourly-pds.s3.amazonaws.com/<YEAR>/36872099999.csv

We keep ALL original columns (union over the yearly files) and only select the winter rows we study:
November-February of four winters, 1 Nov 2021 - 28 Feb 2025.
Nothing else is changed. Output: data_raw.csv
"""
import csv, io, urllib.request, sys

URL = "https://noaa-global-hourly-pds.s3.amazonaws.com/{y}/36872099999.csv"
START, END = "2021-11-01", "2025-03-01"   # END is exclusive
WINTER_MONTHS = {"11", "12", "01", "02"}

out_recs, header = [], []
for year in range(2021, 2026):
    raw = urllib.request.urlopen(URL.format(y=year), timeout=120).read().decode("utf-8")
    reader = csv.reader(io.StringIO(raw))
    h = next(reader)
    header += [c for c in h if c not in header]   # union of columns over years
    idx = {name: i for i, name in enumerate(h)}
    for row in reader:
        rec = {name: row[i] for name, i in idx.items()}
        d = rec["DATE"]
        if START <= d < END and d[5:7] in WINTER_MONTHS:
            out_recs.append(rec)
    print(year, "downloaded", file=sys.stderr)

with open("data_raw.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    w.writerow(header)
    w.writerows([[r.get(c, "") for c in header] for r in out_recs])
print("rows written:", len(out_recs), "columns:", len(header))
