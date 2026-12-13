# Air Astana: freezing fog stops A320neo departures at Almaty

DA Project 2, Task 2. One-page result: **[memo.pdf](memo.pdf)** (Russian version: [memo_ru.pdf](memo_ru.pdf)). Data sources and limits: **[data_note.pdf](data_note.pdf)**.

## 1. Problem and what we want to find

**Problem.** Since November 2025 an Airbus rule forbids take-off of A320neo-family aircraft with Pratt & Whitney PW1100G engines in freezing fog with visibility under 150 m. Air Astana's press service linked evening delays of neo flights from Almaty to supercooled fog and visibility under 150 m; the article adds that Airbus take-off limits apply in such conditions (Azattyq Ruhy, 13.01.2026). 30 of Air Astana's 38 aircraft are A320neo family.

**What we want to find.** In which hours and months of November–February (winters 2021/22–2024/25) the restriction conditions occur at Almaty airport, measured as the share of half-hourly METAR reports with freezing fog and visibility < 150 m, and whether that share changed between the earlier and later winters.

## 2. Process map and bottleneck

```mermaid
flowchart LR
    A[Flight scheduling] --> B[Aircraft allocation<br/>neo or not]
    B --> C[Aircraft and crew preparation,<br/>de-icing]
    C --> D{{"BOTTLENECK<br/>Take-off clearance"}}
    D -- "freezing fog + visibility < 150 m<br/>+ PW1100G neo aircraft" --> E[Restriction applies:<br/>wait / aircraft swap]
    E --> D
    D -- "conditions not met" --> F[Departure]
```

Text version: flight scheduling → aircraft allocation → preparation and de-icing → **take-off clearance (bottleneck)** → departure. If freezing fog, visibility < 150 m and a PW1100G neo aircraft come together, the aircraft waits or is swapped.

## 3. Possible reasons why the bottleneck blocks departures

These are candidate factors, not proven causes. Together they cover weather, aircraft, fleet and planning.

1. **Weather:** freezing fog with very low visibility occurs at the times flights are scheduled.
2. **Aircraft:** the engine-specific Airbus restriction applies to PW1100G neo aircraft.
3. **Fleet allocation:** few aircraft not covered by the rule are available (8 of 38).
4. **Operational planning:** departure times are not matched to high-risk weather periods.

We test reason 1 first: it is the most likely driver of *when* the block happens, and the only one measurable with public data (historical METAR). Reason 2 is a fixed fact (the rule). Reasons 3 and 4 need the airline's internal schedule and fleet data.

## 4. Hypotheses and results

All tests use **only real data**: 22,406 METAR reports of Almaty airport, Nov–Feb 2021/22–2024/25. Significance level 0.05. H0-1…H0-3 were written before the tests; the four-month test was added after seeing the data and is labelled as such.

| Pair | H1 | H0 | Result |
|---|---|---|---|
| 1 | Restricted half-hours are more frequent at 22:00–10:00 | The share is the same at 22:00–10:00 and 10:00–22:00 | **H0 rejected**: 4.65 % vs 0.95 %, χ² = 281, p < 0.001 |
| 2 | They are more frequent in December–January than in November + February | The share is the same in December–January and November + February | **H0 rejected**; H1-2 is supported only in the grouped form: 3.16 % vs 2.40 %, χ² = 11.7, p < 0.001. However, the monthly results show that the grouping oversimplifies the seasonal pattern, as February has the highest restriction frequency. |
| follow-up (added after seeing the data) | The share differs between months | The share is the same in November, December, January and February | **H0 rejected**: χ² = 92.7, p < 0.001. November 0.98 %, December 3.18 %, January 3.14 %, February 3.84 % |
| 3 | The share differs between winters 2021–23 and 2023–25 | The share is the same in both periods | **H0 not rejected**: 2.71 % vs 2.88 %, p = 0.47. No statistically significant difference was detected between the earlier and later winters. |

**Robustness check (daily data).** Chi-square assumes independent observations, but half-hourly reports in one fog episode are related. Repeated with one value per day: H0-1 paired Wilcoxon on 476 days, p = 7.7 × 10⁻¹³ (rejected); H0-2 Mann-Whitney p = 0.024 (rejected, much weaker); four months Kruskal-Wallis p = 0.001 (rejected); H0-3 Mann-Whitney p = 0.92 (not rejected). Every conclusion keeps its direction; neighbouring days can still be related.

**Scenario (assumption, not a test).** With an assumed 40 Air Astana departures a day from Almaty and today's fleet mix, about 100 neo departures per winter (2.1 %) would meet the restriction; the median time until the next report without the restriction is 115 min. Caveats: the 40 a day assume the 46,980 flights in the source are one year (the article does not state the period); 291 departures with no METAR within 45 min are counted as not affected; 115 min is time until the restriction ends, not a measured aircraft delay.

**Advice.** Goldratt step 2, Exploit, without purchasing additional aircraft: in December–February, put aircraft not covered by the rule on 22:00–10:00 departures, move neo rotations to the day where possible, and decide the evening before from the TAF forecast. Not verified: that there are enough slots and spare non-neo aircraft for this swap. Next: an A/B test on half of the morning wave for one winter with the airline's real delay data.

## Files

```
project2-air-astana/
├── data_raw.csv               # REAL raw METAR, Almaty airport (NOAA), Nov–Feb 2021/22–2024/25: 24,845 rows, all original columns
├── data_clean.csv             # REAL, cleaned: one row = one half-hourly weather report (22,406 rows × 15) — used in all tests
├── data_dictionary.csv        # every column: meaning, type, unit, allowed range, missing code, source
├── analysis.ipynb             # problem, process, reasons, raw → clean, data dictionary, tests + daily robustness check, chart, scenario, bias check
├── scenario_departures.csv    # SIMULATED scenario (19,120 rows), not used in tests
├── scripts/01_download_weather.py   # downloads data_raw.csv
├── scripts/02_simulate_flights.py   # builds scenario_departures.csv (seed 42), all assumptions listed at the top
├── chart_restriction_by_hour.png
├── data_note.pdf              # 1 page: sources, what is in it, what is missing, what not to use it for
├── memo.pdf                   # 1 page: problem → bottleneck → H1 → H0 → result → advice
└── memo_ru.pdf                # the same memo in Russian
```

## How to reproduce

```bash
pip install pandas numpy scipy matplotlib jupyter
python scripts/01_download_weather.py          # optional: data_raw.csv is already in the repo
jupyter nbconvert --to notebook --execute analysis.ipynb
```
Running the notebook again gives the same files.

## Data dictionary (`data_clean.csv`)

Missing-value code: empty cell.

| Column | Meaning | Type | Unit | Allowed range | Missing |
|---|---|---|---|---|---|
| obs_time_utc | Time of the weather report, UTC | datetime | – | Nov 2021 – Feb 2025 | none |
| obs_time_local | Time of the report, Almaty civil time (UTC+6 until 1 Mar 2024, UTC+5 after) | datetime | – | Nov–Feb | none |
| date_local | Local date | date | – | Nov–Feb | none |
| hour_local | Local hour | integer | hour | 0–23 | none |
| month | Month | integer | – | 11, 12, 1, 2 | none |
| winter | Winter season | category | – | 2021/22 … 2024/25 | none |
| time_band | Part of the day | category | – | night_morning_22_10, day_evening_10_22 | none |
| visibility_m | Prevailing visibility | float | m | 0–9999 (9999 = 10 km+) | empty |
| temp_c | Air temperature | float | °C | −25 to 22 | empty |
| dewpoint_c | Dew point | float | °C | −28 to 10 | empty |
| rel_humidity_pct | Relative humidity (from T and dew point) | float | % | 0–100 | empty |
| wind_ms | Wind speed | float | m/s | 0–13 | empty |
| cloud_base_m | Lowest cloud base (22000 = unlimited) | float | m | 0–22000 | empty = none reported |
| weather_code | Main weather phenomenon | category | – | FZFG, FG, SN, RA, BR, FU, HZ, NONE | none |
| neo_takeoff_restricted | **Target**: 1 = freezing fog AND visibility < 150 m | binary | 0/1 | 0, 1 | none |

## Bias check

The tests use real weather reports from one station (Almaty airport). They show *when* the restriction conditions happen, not how Air Astana actually reacted: there is no public flight-by-flight delay data for Air Astana, so the link between fog and late flights rests on airline statements in the news, and the departure numbers are a scenario. Half-hourly reports are not independent; the daily robustness check keeps every conclusion. Period: November–February of four winters, 2021/22–2024/25; the Airbus rule started in November 2025, and NOAA had no 2025/26 winter data when downloaded. The first 5–6 local hours of 1 November of each winter are missing because the raw file was cut by UTC date; these are night hours in the month with the fewest restrictions, so this works slightly against H1-1, not for it. METAR visibility is one value for the whole airport; runway visual range can differ. The engine assumption (all 30 neo aircraft have PW1100G) affects only the scenario.

## Evidence that the problem is real

1. AIAA, 02.12.2025: Airbus cold-weather take-off restriction for A320neo with PW1100G, freezing fog, visibility < 150 m — https://aiaa.org/?p=30384
2. BES.media, 15.11.2025: Air Astana reports delays of neo flights, citing weather; the article adds the Airbus restriction for A320neo, A321neo, A321LR in supercooled fog with visibility < 150 m — https://bes.media/news/zaderzhivayutsya-reysi-na-samoletah-semeystva-airbus-neo-aviakompanii-air-astana-7cf29f/
3. Caliber.az, 15.11.2025: Airbus restrictions and snowfall disrupt Almaty flights — https://caliber.az/en/post/weather-chaos-in-kazakhstan-airbus-restrictions-and-heavy-snowfall-disrupt-flights
4. Azattyq Ruhy, 13.01.2026: Air Astana's press service links evening delays of neo flights from Almaty to supercooled fog and visibility < 150 m; a FlyArystan backup aircraft used for some flights; the article adds that Airbus take-off limits apply in such conditions — https://rus.azattyq-ruhy.kz/news/101137-reisy-air-astana-iz-almaty-zaderzhivaiutsia-iz-za-tumana-i-ogranichenii-airbus
5. BES.media, 28.01.2026: Air Astana reported delays of A320neo flights from Almaty; the article links them to weather-related operational restrictions — https://bes.media/amp/reysi-air-astana-iz-almati-zaderzhivayutsya-iz-za-pogodi/

## Data sources (downloaded 12 December 2026)

- NOAA Global Hourly / ISD, station 36872099999 (UAAA), one file per year:
  - 2021: https://noaa-global-hourly-pds.s3.amazonaws.com/2021/36872099999.csv
  - 2022: https://noaa-global-hourly-pds.s3.amazonaws.com/2022/36872099999.csv
  - 2023: https://noaa-global-hourly-pds.s3.amazonaws.com/2023/36872099999.csv
  - 2024: https://noaa-global-hourly-pds.s3.amazonaws.com/2024/36872099999.csv
  - 2025: https://noaa-global-hourly-pds.s3.amazonaws.com/2025/36872099999.csv
- Air Astana fleet: https://planefinder.net/data/airline/KZR/fleet
- Engines: Airbus, Air Astana's first A321LR, "Powered by Pratt & Whitney engines" — https://www.airbus.com/en/newsroom/press-releases/2019-09-air-astana-takes-delivery-of-its-first-a321lr ; Aviation Week, 23.01.2018, PW1100G on Air Astana A320neo and A321neo — https://aviationweek.com/air-transport/satisfied-pw1100-air-astana-flying-a321neo
- Air Astana FY2025 results (fleet 34 + 28): https://www.stockopedia.com/share-prices/air-astana-ao-LON:AIRA/news/air-astana-jsc-results-for-the-q4-and-fy-ended-31-december-2025-019e6a14-a227-7c51-920a-517c45d1ef20/
- Air Astana group punctuality 74 % (period not stated): https://bes.media/news/v-kazahstane-zapustili-reyting-punktualnosti-aviakompaniy-u-air-astana-scat-i-qazaq-air-otsenka-do-75/

No personal data: no names, phones, IIN or addresses.
