"""Step 2 (SCENARIO, not a hypothesis test): how many Air Astana departures from Almaty
would fall into the real restriction half-hours, and how long they would have to wait.

This script is NOT used for any H0 test. All three hypothesis tests use only real data
(data_clean.csv). The scenario only puts the tested result into business terms.

REAL inputs
- data_clean.csv (NOAA METAR, Almaty airport): when each restriction episode starts and ends.
- Fleet mix of Air Astana (planefinder.net, KZR fleet page, read Dec 2026):
  A321neo 19, A320neo 11, A321 3, B767 3, B787 1, E190-E2 (E290) 1.
- Engines: Airbus says Air Astana's A321LR are powered by Pratt & Whitney engines (Airbus press
  release, Sep 2019); Aviation Week (23 Jan 2018) reports PW1100G engines on its A320neo and A321neo.
  We found no source of a CFM LEAP-powered aircraft at Air Astana, so we ASSUME all 30 A320neo-family
  aircraft have PW1100G engines and fall under the Airbus rule. If some do not, the numbers below are
  an upper bound.
- Group punctuality anchor (not used in the calculation, only for context): 74 %
  (12,111 of 46,980 flights delayed; BES.media 20 Nov 2024; period not stated in the article).

ASSUMPTIONS (simulated, random seed 42)
- 40 Air Astana departures a day from Almaty: 46,980 group flights / 365 = 129 a day;
  Air Astana brand = 34 of 62 group aircraft (~55 %, FY2025 results); ~55 % of its departures
  assumed to leave from the Almaty hub -> 129 * 0.55 * 0.55 = 39 -> 40.
- Departure hours follow an assumed hub profile with morning and evening waves (hour_w below).
- Aircraft type of each departure is drawn in proportion to the fleet mix.
- The 46,980 flights are ASSUMED to be one year of flights; the article does not state the period.
- Departures with no METAR within 45 minutes are counted as NOT affected.
- No delay model: the "wait" is the time from the scheduled departure until the next METAR
  without the restriction. It is NOT the real delay of an aircraft. Real delays also include de-icing and re-sequencing,
  and the airline may swap aircraft, so the real effect can be larger or smaller.
Output: scenario_departures.csv
"""
import numpy as np, pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
DEPS_PER_DAY = 40

w = pd.read_csv("data_clean.csv", parse_dates=["obs_time_local"]).sort_values("obs_time_local")

hour_w = np.array([3, 2, 1, 1, 1, 1, 5, 7, 7, 6, 5, 4, 5, 4, 4, 4, 4, 5, 6, 6, 5, 5, 5, 4], float)
hour_w /= hour_w.sum()
fleet = {"A321neo": 19, "A320neo": 11, "A321": 3, "B767": 3, "B787": 1, "E190-E2": 1}
types = np.array(list(fleet)); type_p = np.array(list(fleet.values()), float); type_p /= type_p.sum()

rows = []
for day in pd.Series(w["obs_time_local"].dt.normalize().unique()):
    hours = rng.choice(24, size=DEPS_PER_DAY, p=hour_w)
    mins = rng.choice(np.arange(0, 60, 5), size=DEPS_PER_DAY)
    for h, m in zip(hours, mins):
        rows.append((day + pd.Timedelta(hours=int(h), minutes=int(m)), rng.choice(types, p=type_p)))
f = pd.DataFrame(rows, columns=["sched_departure_local", "aircraft_type"]).sort_values("sched_departure_local")

# latest real report at or before departure (max 45 min old); first later report without restriction
f = pd.merge_asof(f, w[["obs_time_local", "neo_takeoff_restricted"]], left_on="sched_departure_local",
                  right_on="obs_time_local", direction="backward", tolerance=pd.Timedelta("45min"))
ok = w.loc[w["neo_takeoff_restricted"] == 0, ["obs_time_local"]].rename(columns={"obs_time_local": "clear_time"})
f = pd.merge_asof(f, ok, left_on="sched_departure_local", right_on="clear_time", direction="forward")

f["pw1100g_neo"] = f["aircraft_type"].isin(["A321neo", "A320neo"]).astype(int)
f["restricted_at_departure"] = f["neo_takeoff_restricted"]          # empty = no METAR within 45 min
f["affected"] = ((f["pw1100g_neo"] == 1) & (f["restricted_at_departure"] == 1)).astype(int)
wait = (f["clear_time"] - f["sched_departure_local"]).dt.total_seconds() / 60
f["wait_until_clear_min"] = np.where(f["affected"] == 1, wait.round(), np.nan)
f.insert(0, "departure_id", ["SCN-%05d" % i for i in range(len(f))])
f["sched_departure_local"] = f["sched_departure_local"].dt.strftime("%Y-%m-%d %H:%M")
f[["departure_id", "sched_departure_local", "aircraft_type", "pw1100g_neo", "restricted_at_departure",
   "affected", "wait_until_clear_min"]].to_csv("scenario_departures.csv", index=False)
print("scenario departures:", len(f), "| affected:", int(f["affected"].sum()), "| seed:", SEED)
