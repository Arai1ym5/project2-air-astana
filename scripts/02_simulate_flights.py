"""Step 2: simulated Air Astana departure log from Almaty, built on REAL weather.

What is real and what is simulated
- REAL: the weather at every departure (weather_clean.csv, NOAA METAR for UAAA),
  including when each freezing-fog episode starts and ends.
- REAL anchors (numbers taken from public sources, see data_note.pdf):
    * punctuality of the Air Astana group: 74 % (12,111 of 46,980 flights delayed),
      BES.media, 20 Nov 2024
    * Air Astana fleet mix (Dec 2026): A321neo 19, A320neo 11, A321ceo 3,
      B767 3, B787 1, E190-E2 1 (planefinder.net, fleet page)
    * group fleet split: 34 Air Astana + 28 FlyArystan aircraft at end 2025
      (Air Astana FY2025 results)
    * Airbus rule from Nov 2025: no take-off for A320neo family (PW1100G engines)
      in freezing fog with visibility < 150 m (BES.media 15 Nov 2025; AIAA 2 Dec 2025)
- SIMULATED (assumptions, fixed random seed):
    * 40 Air Astana departures a day from Almaty:
      46,980 group flights / 365 = 129 a day; Air Astana brand ~55 % of the fleet (34/62);
      ~55 % of its departures assumed to leave from the Almaty hub -> 129*0.55*0.55 = 39 -> 40
    * departure times follow an assumed hub profile (waves morning and evening)
    * normal delays: 76 % of flights leave within 0-15 min, others 15 min + exponential(mean 40)
    * low visibility (< 550 m) slows every departure: + exponential(mean 20) min
    * snow: de-icing + exponential(mean 15) min
    * neo-family aircraft under the Airbus rule wait until the first METAR without the
      restriction, + uniform 20-60 min to re-sequence; waits above 600 min -> cancelled
The scenario applies today's fleet and today's rule to four real winters (2021/22-2024/25).
Output: flights_simulated.csv
"""
import numpy as np, pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
DEPS_PER_DAY = 40

w = pd.read_csv("weather_clean.csv", parse_dates=["obs_time_local"]).sort_values("obs_time_local")

# assumed share of daily departures by local hour (sums to 1)
hour_w = np.array([3, 2, 1, 1, 1, 1, 5, 7, 7, 6, 5, 4, 5, 4, 4, 4, 4, 5, 6, 6, 5, 5, 5, 4], float)
hour_w /= hour_w.sum()

fleet = {"A321neo": 19, "A320neo": 11, "A321ceo": 3, "B767": 3, "B787": 1, "E190-E2": 1}
types = np.array(list(fleet)); type_p = np.array(list(fleet.values()), float); type_p /= type_p.sum()
NEO = {"A321neo", "A320neo"}

days = pd.Series(w["obs_time_local"].dt.normalize().unique())
rows = []
for day in days:
    hours = rng.choice(24, size=DEPS_PER_DAY, p=hour_w)
    mins = rng.choice(np.arange(0, 60, 5), size=DEPS_PER_DAY)
    for h, m in zip(hours, mins):
        t = day + pd.Timedelta(hours=int(h), minutes=int(m))
        ac = rng.choice(types, p=type_p)
        intl = 1 if ac in ("B767", "B787") else int(rng.random() < 0.5)
        rows.append((t, ac, "international" if intl else "domestic"))
f = pd.DataFrame(rows, columns=["sched_departure_local", "aircraft_type", "route_type"])
f = f.sort_values("sched_departure_local").reset_index(drop=True)

# attach the latest real weather report at or before the scheduled time (max 45 min old)
f = pd.merge_asof(f, w[["obs_time_local", "visibility_m", "weather_code", "neo_takeoff_restricted"]],
                  left_on="sched_departure_local", right_on="obs_time_local",
                  direction="backward", tolerance=pd.Timedelta("45min"))

# time when each restriction episode ends = first later report without the restriction
w_ok = w.loc[w["neo_takeoff_restricted"] == 0, ["obs_time_local"]].rename(columns={"obs_time_local": "clear_time"})
f = pd.merge_asof(f, w_ok, left_on="sched_departure_local", right_on="clear_time", direction="forward")

n = len(f)
normal = np.where(rng.random(n) < 0.76, np.clip(rng.normal(2, 5, n), 0, 15), 15 + rng.exponential(40, n))
lowvis = np.where(f["visibility_m"] < 550, rng.exponential(20, n), 0)
snow = np.where(f["weather_code"] == "SN", rng.exponential(15, n), 0)
delay = normal + lowvis + snow

is_neo = f["aircraft_type"].isin(NEO).to_numpy()
restricted = (f["neo_takeoff_restricted"] == 1).to_numpy() & is_neo
wait = (f["clear_time"] - f["sched_departure_local"]).dt.total_seconds().to_numpy() / 60
fog_delay = wait + rng.uniform(20, 60, n)
delay = np.where(restricted, np.maximum(delay, fog_delay), delay)
cancelled = restricted & (fog_delay > 600)

out = pd.DataFrame({
    "flight_id": ["KC-SIM-%05d" % i for i in range(n)],
    "sched_departure_local": f["sched_departure_local"].dt.strftime("%Y-%m-%d %H:%M"),
    "aircraft_type": f["aircraft_type"],
    "route_type": f["route_type"],
    "cancelled": cancelled.astype(int),
    "delay_min": np.where(cancelled, np.nan, np.round(delay)),
})
out.to_csv("flights_simulated.csv", index=False)
print("flights simulated:", len(out), "| seed:", SEED)
