# Air Astana: freezing fog stops A320neo departures at Almaty

DA Project 2, Task 2. One-page result: **[memo.pdf](memo.pdf)** (Russian version: [memo_ru.pdf](memo_ru.pdf)). Data sources and limits: **[data_note.pdf](data_note.pdf)**.

| | |
|---|---|
| **Problem** | Since November 2025 an Airbus rule forbids take-off of A320neo-family aircraft with PW1100G engines in freezing fog with visibility under 150 m. Air Astana's press service linked evening delays of neo flights from Almaty to supercooled fog, visibility under 150 m and Airbus take-off limits (Azattyq Ruhy, 13.01.2026). |
| **Bottleneck** | The take-off of PW1100G neo aircraft at Almaty during freezing-fog half-hours. |
| **H0-1 / result** | The share of restricted half-hours is the same at 22:00–10:00 and 10:00–22:00. **Rejected**: 4.65 % vs 0.95 %, χ² = 281, p < 0.001. |
| **H0-2 / result** | The share is the same in December–January and in November + February. **Rejected**: 3.16 % vs 2.40 %, χ² = 11.7, p < 0.001. **But the grouping is misleading**: February, in the "edge" group, is the highest month, so H1-2 is not supported as written. |
| **Follow-up test** (added after seeing the data) | The share is the same in all four months. **Rejected**: χ² = 92.7, p < 0.001. November is low (0.98 %), February high (3.84 %), December and January in between (3.18 %, 3.14 %). Risk season: December–February. |
| **H0-3 / result** | The share is the same in winters 2021–23 and 2023–25. **Not rejected**: 2.71 % vs 2.88 %, p = 0.47. |
| **Scenario** (assumption, not a test) | With 40 departures a day and today's fleet, about 100 neo departures per winter would meet the restriction; real wait until it ends: median 115 min. |
| **Advice** | December–February: put aircraft not covered by the rule on 22:00–10:00 departures, move neo rotations to the day, decide the evening before from the TAF forecast. Not verified: that there are enough night/morning slots and spare non-neo aircraft for this swap. |

All hypothesis tests use **only real data** (22,406 METAR reports). The simulated departures are a separate scenario that is not used in any test.

## Files

```
project2-air-astana/
├── data_raw.csv               # REAL raw METAR, Almaty airport (NOAA), Nov–Feb 2021/22–2024/25: 24,845 rows, all original columns
├── data_clean.csv             # REAL, cleaned: one row = one half-hourly weather report (22,406 rows × 15) — used in all tests
├── data_dictionary.csv        # every column: meaning, type, unit, allowed range, missing code, source
├── analysis.ipynb             # raw → clean, data dictionary, 3 hypothesis tests, chart, scenario, bias check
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

The tests use real weather reports from one station (Almaty airport). They show *when* the restriction conditions happen, not how Air Astana actually reacted: there is no public flight-by-flight delay data for Air Astana, so the link between fog and late flights rests on airline statements in the news, and the departure numbers are a scenario. Period: November–February of four winters, 2021/22–2024/25; the Airbus rule started in November 2025, and NOAA had no 2025/26 winter data when downloaded. The first 5–6 local hours of 1 November of each winter are missing because the raw file was cut by UTC date; these are night hours in the month with the fewest restrictions, so this works slightly against H1-1, not for it. METAR visibility is one value for the whole airport; runway visual range can differ. The engine assumption (all 30 neo aircraft have PW1100G) affects only the scenario.

## Evidence that the problem is real

1. AIAA, 02.12.2025: Airbus cold-weather take-off restriction for A320neo with PW1100G, freezing fog, visibility < 150 m — https://aiaa.org/?p=30384
2. BES.media, 15.11.2025: Air Astana reports delays of neo flights, citing weather; the article adds the Airbus restriction for A320neo, A321neo, A321LR in supercooled fog with visibility < 150 m — https://bes.media/news/zaderzhivayutsya-reysi-na-samoletah-semeystva-airbus-neo-aviakompanii-air-astana-7cf29f/
3. Caliber.az, 15.11.2025: Airbus restrictions and snowfall disrupt Almaty flights — https://caliber.az/en/post/weather-chaos-in-kazakhstan-airbus-restrictions-and-heavy-snowfall-disrupt-flights
4. Azattyq Ruhy, 13.01.2026: Air Astana's press service links evening delays of neo flights from Almaty to supercooled fog, visibility < 150 m and Airbus take-off limits; a FlyArystan backup aircraft used for some flights — https://rus.azattyq-ruhy.kz/news/101137-reisy-air-astana-iz-almaty-zaderzhivaiutsia-iz-za-tumana-i-ogranichenii-airbus
5. BES.media, 28.01.2026: Air Astana reports delays of A320neo flights from Almaty, citing weather restrictions — https://bes.media/amp/reysi-air-astana-iz-almati-zaderzhivayutsya-iz-za-pogodi/

## Data sources (downloaded 12 December 2026)

- NOAA Global Hourly / ISD, station 36872099999 (UAAA): https://noaa-global-hourly-pds.s3.amazonaws.com/2024/36872099999.csv (one file per year, 2021–2025)
- Air Astana fleet: https://planefinder.net/data/airline/KZR/fleet
- Engines: Airbus, Air Astana's first A321LR, "Powered by Pratt & Whitney engines" — https://www.airbus.com/en/newsroom/press-releases/2019-09-air-astana-takes-delivery-of-its-first-a321lr ; Aviation Week, 23.01.2018, PW1100G on Air Astana A320neo and A321neo — https://aviationweek.com/air-transport/satisfied-pw1100-air-astana-flying-a321neo
- Air Astana FY2025 results (fleet 34 + 28): https://www.stockopedia.com/share-prices/air-astana-ao-LON:AIRA/news/air-astana-jsc-results-for-the-q4-and-fy-ended-31-december-2025-019e6a14-a227-7c51-920a-517c45d1ef20/
- Air Astana group punctuality 74 % (period not stated): https://bes.media/news/v-kazahstane-zapustili-reyting-punktualnosti-aviakompaniy-u-air-astana-scat-i-qazaq-air-otsenka-do-75/

No personal data: no names, phones, IIN or addresses.
