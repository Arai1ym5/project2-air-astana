# Air Astana: freezing fog stops A320neo departures at Almaty

DA Project 2, Task 2. One-page result: **[memo.pdf](memo.pdf)**. Data sources and limits: **[data_note.pdf](data_note.pdf)**.

| | |
|---|---|
| **Problem** | In winter, Air Astana flights on A320neo-family aircraft leave Almaty hours late in freezing fog. Since November 2025 an Airbus rule bans take-off of PW1100G-powered neo aircraft in freezing fog with visibility under 150 m. |
| **Bottleneck** | The take-off step for neo aircraft at Almaty during freezing-fog hours. |
| **H0-1 / result** | The share of half-hours with the restriction is the same at 22:00–10:00 and 10:00–22:00. **Rejected**: 4.67 % vs 0.95 %, χ² = 283, p < 0.001 (real data). |
| **H0-2 / result** | On fog days, mean delay of neo flights equals other aircraft types. **Rejected**: +16.3 min (36.9 vs 20.6), Welch t = 9.45, p < 0.001 (simulated flights on real weather). |
| **H0-3 / result** | The share is the same in winters 2021–23 and 2023–25. **Not rejected**: 2.74 % vs 2.87 %, p = 0.58 (real data). |
| **Advice** | November–February: put the 8 non-neo aircraft on 22:00–10:00 departures, move neo rotations to the day, switch plans the evening before when the TAF forecast shows freezing fog. |

## Files

```
project2-air-astana/
├── data_raw.csv                 # REAL raw METAR, Almaty airport, NOAA, Nov–Feb 2021/22–2024/25 (24,845 rows, all original columns)
├── weather_clean.csv            # REAL, cleaned: one row = one half-hourly weather report (22,448 rows × 15)
├── flights_simulated.csv        # SIMULATED departure log (19,280 rows), see data_note.pdf
├── data_clean.csv               # FINAL dataset: departures + real weather (19,280 rows × 20)
├── data_dictionary.csv          # every column: meaning, type, unit, allowed range, missing code, source
├── analysis.ipynb               # raw → clean, data dictionary, 3 hypothesis tests, chart, bias check
├── scripts/01_download_weather.py   # downloads data_raw.csv
├── scripts/02_simulate_flights.py   # builds flights_simulated.csv (seed 42)
├── chart_restriction_by_hour.png
├── data_note.pdf                # 1 page: sources, what is in it, what is missing, what not to use it for
└── memo.pdf                     # 1 page: problem → bottleneck → H1 → H0 → result → advice
```

## How to reproduce

```bash
pip install pandas numpy scipy matplotlib jupyter
python scripts/01_download_weather.py          # optional: data_raw.csv is already in the repo
jupyter nbconvert --to notebook --execute analysis.ipynb
```
The notebook cleans the weather, runs the simulation (seed 42), builds `data_clean.csv` and runs the tests. Running it again gives the same files.

## Data dictionary (`data_clean.csv`)

Missing-value code: empty cell. `delay_min` is empty only when `cancelled` = 1. Weather columns are empty for ~2 % of departures that fall into gaps of the METAR archive.

| Column | Meaning | Type | Unit | Allowed range | Source |
|---|---|---|---|---|---|
| flight_id | Anonymous id of a simulated departure | text | – | KC-SIM-00000…19279 | simulated |
| sched_departure_local | Scheduled departure, Almaty local time | datetime | YYYY-MM-DD HH:MM | Nov–Feb, 2021–2025 | simulated |
| date_local | Local date | date | YYYY-MM-DD | as above | simulated |
| winter | Winter season | category | – | 2021/22 … 2024/25 | derived |
| month | Month | integer | month | 11, 12, 1, 2 | derived |
| hour_local | Hour of departure | integer | hour | 0–23 | derived |
| time_band | Part of the day | category | – | night_morning_22_10, day_evening_10_22 | derived |
| aircraft_type | Aircraft type | category | – | A321neo, A320neo, A321ceo, B767, B787, E190-E2 | simulated, real fleet shares |
| neo_family | 1 = A320neo family (covered by the Airbus rule) | binary | 0/1 | 0, 1 | derived |
| route_type | Domestic or international | category | – | domestic, international | simulated |
| visibility_m | Visibility | float | m | 0–9999 (9999 = 10 km+) | **real** METAR |
| temp_c | Air temperature | float | °C | −25 to 22 | **real** METAR |
| rel_humidity_pct | Relative humidity (from T and dew point) | float | % | 0–100 | **real**, derived |
| wind_ms | Wind speed | float | m/s | 0–13 | **real** METAR |
| weather_code | Main weather phenomenon | category | – | FZFG, FG, SN, RA, BR, FU, HZ, NONE | **real** METAR |
| neo_takeoff_restricted | 1 = freezing fog AND visibility < 150 m | binary | 0/1 | 0, 1 | **real**, derived |
| fog_day | 1 = the date had at least one restricted report | binary | 0/1 | 0, 1 | **real**, derived |
| cancelled | 1 = cancelled (fog wait over 600 min) | binary | 0/1 | 0, 1 | simulated |
| delay_min | Departure delay | float | min | 0–600 | simulated on real weather |
| delayed_15 | **Target**: 1 = delay over 15 min or cancelled | binary | 0/1 | 0, 1 | derived |

## Bias check

The weather data is real, but the departure log is simulated, because there is no public flight-by-flight delay data for Air Astana. The number of departures, departure hours and normal delays are assumptions anchored to public figures (74 % punctuality, fleet mix). FlyArystan, other airlines and arrivals are not included. Only November–February of four winters are covered; the Airbus rule started in November 2025, so the flights are a scenario that applies today's fleet and rule to real past winters. H0-1 and H0-3 use only real data. In H0-2 the direction follows from the rule; the size of the gap comes from real fog durations. If the airline already swaps aircraft in fog, the real gap is smaller.

## Evidence that the problem is real

1. BES.media, 15.11.2025: Air Astana neo flights delayed; Airbus restriction in supercooled fog, visibility < 150 m — https://bes.media/news/zaderzhivayutsya-reysi-na-samoletah-semeystva-airbus-neo-aviakompanii-air-astana-7cf29f/
2. Caliber.az, 15.11.2025: Airbus restrictions and snowfall disrupt Almaty flights — https://caliber.az/en/post/weather-chaos-in-kazakhstan-airbus-restrictions-and-heavy-snowfall-disrupt-flights
3. AIAA, 02.12.2025: Airbus cold-weather take-off restriction for A320neo with PW1100G — https://aiaa.org/?p=30384
4. Azattyq Ruhy, 13.01.2026: evening Air Astana flights from Almaty delayed, visibility < 150 m, FlyArystan backup aircraft — https://rus.azattyq-ruhy.kz/news/101137-reisy-air-astana-iz-almaty-zaderzhivaiutsia-iz-za-tumana-i-ogranichenii-airbus
5. BES.media, 28.01.2026: A320neo flights from Almaty delayed by fog restrictions — https://bes.media/amp/reysi-air-astana-iz-almati-zaderzhivayutsya-iz-za-pogodi/

## Data sources (downloaded 12 December 2026)

- NOAA Global Hourly / ISD, station 36872099999 (UAAA): https://noaa-global-hourly-pds.s3.amazonaws.com/2024/36872099999.csv (one file per year, 2021–2025)
- Air Astana group punctuality 74 %: https://bes.media/news/v-kazahstane-zapustili-reyting-punktualnosti-aviakompaniy-u-air-astana-scat-i-qazaq-air-otsenka-do-75/
- Air Astana fleet: https://planefinder.net/data/airline/KZR/fleet
- Air Astana FY2025 results (fleet 34 + 28): https://www.stockopedia.com/share-prices/air-astana-ao-LON:AIRA/news/air-astana-jsc-results-for-the-q4-and-fy-ended-31-december-2025-019e6a14-a227-7c51-920a-517c45d1ef20/

No personal data: flight ids are anonymous, no names, phones, IIN or addresses.
