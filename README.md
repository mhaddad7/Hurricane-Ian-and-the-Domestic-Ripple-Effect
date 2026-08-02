# 🌀 Hurricane Ian — The Domestic Ripple Effect
### A collaborative analytics engineering project

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=flat&logo=jupyter&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Wrangling-150458?style=flat&logo=pandas&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-Transformation-FF694B?style=flat&logo=dbt&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Data%20Warehouse-4169E1?style=flat&logo=postgresql&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-RDS-232F3E?style=flat&logo=amazonwebservices&logoColor=white)

---

## 📋 Project Overview

> Hurricane Ian made landfall in southwest Florida on 28 September 2022, closing or
> severely restricting operations at Florida's major airports for several days.
> This repository holds a shared warehouse layer built with dbt on PostgreSQL (AWS RDS),
> plus a set of independent analyses run on top of it — each approaching the storm's
> operational footprint from a different angle.
>
> The analysis documented below asks what happened **outside** Florida: when Florida
> stopped receiving flights, which non-Florida airports absorbed the damage?

**Repository:** [`da_analytics_engineering_project_09032026`](https://github.com/mhaddad7/da_analytics_engineering_project_09032026)

---

## 📦 Data

| | |
|---|---|
| **Flight operations** | FAA — domestic US flights, September–October 2022 |
| **Weather** | [Meteostat](https://meteostat.net/) — hourly observations, same period |
| **Reference** | Airport and region lookup tables (FAA codes, city, coordinates, timezone) |
| **Warehouse** | PostgreSQL on AWS RDS |

> The flight dataset covers the full domestic US network for a two-month window
> centred on the storm, which is what makes the ripple-effect question answerable —
> disruption can be traced to airports thousands of kilometres from the landfall site.

---

## 🧱 Analytics Engineering — dbt

The warehouse follows a two-layer dbt structure. There is no marts layer by design:
the `prep_` models are the analysis-ready interface, consumed directly from Jupyter
via SQLAlchemy.

```
Sources (raw)                     Staging                      Prep
──────────────────────────────────────────────────────────────────────────────
airports          ──┐
                    ├──►  staging_airports        ──►  prep_airports
regions           ──┘

flights_ian       ─────►  staging_flights_ian     ──►  prep_flights

weather_hourly_ian ────►  staging_weather_hourly  ──►  prep_weather_hourly
```

**Layer responsibilities**

| Layer | Purpose |
|---|---|
| **Sources** | Raw loads in the `hurricane_ian` schema — FAA flight records, Meteostat hourly observations (stored as raw JSON), airport and region reference data |
| **`staging_`** | Unpacking and typing the raw layer — JSON extraction, casting, renaming, and resolving reference joins so downstream models read from one clean table per subject |
| **`prep_`** | Analysis-ready tables — derived columns, unit conversions, type conversions, and calendar attributes |

**What each model does**

- `staging_weather_hourly` — the heaviest staging step. Meteostat data lands as a nested JSON payload, so this model explodes `extracted_data -> 'data'` into rows with `JSON_ARRAY_ELEMENTS`, then casts each key into a typed, human-readable column (`temp` → `temp_c`, `wspd` → `wind_speed_kmh`, and so on).
- `staging_airports` — joins the airport reference to the region lookup on `country`, so region is available downstream without a repeated join.
- `staging_flights_ian` — a pass-through view over the raw flight table, materialised as a view to keep the layer thin.
- `prep_flights` — converts the integer `HHMM` time fields into true `TIME` values, adds `INTERVAL` counterparts for every duration column (delays, air time, elapsed time) so durations can be used in time arithmetic directly, and converts distance from miles to kilometres.
- `prep_airports` — column selection and ordering over the staged join, exposing `faa`, `city`, `country`, `region`, `lat`/`lon`, altitude, timezone.
- `prep_weather_hourly` — adds calendar attributes (date, time, hour, month name, weekday, calendar week, day/month/year parts) and a `day_part` band splitting the clock into night, day, and evening.

**Design notes**

- The `prep_` layer is deliberately the last dbt step. Each analyst pulls the same
  clean tables into their own notebook and applies their own scoping, so analytical
  choices stay visible in the notebook rather than being baked into the warehouse.
- Weather models are built and available but were not used in the analysis below —
  it is a network-effects question, not a meteorological one.

---

## 🔍 Analysis Angle — Quantifying the Domestic Ripple Effect
**Analyst:** Mohamad Haddad

> When Hurricane Ian shut down Florida's airports, the disruption did not stay in
> Florida. Every cancelled Florida flight has a counterpart airport somewhere else in
> the country. This analysis identifies which non-Florida airports absorbed the
> heaviest secondary damage, measured as the change in cancellation and significant
> delay rates against a clean pre-storm baseline.

| | |
|---|---|
| **Business focus** | Network resilience and secondary disruption |
| **Methods** | Period-over-period rate comparison, percentage-point change, composite weighted scoring, volume-threshold filtering |
| **Key tools** | dbt · PostgreSQL · AWS RDS · Python · pandas · SQLAlchemy · matplotlib · seaborn |
| **Notebook** | `notebooks/HADDAD_ripple_effect_beyond_florida.ipynb` |

### Method

**Scope.** Only flights connecting a Florida airport to a non-Florida airport at
exactly one end. Intra-Florida flights and the Florida airports themselves are
excluded — those sit within a colleague's analysis. Florida is defined as
`TPA, MIA, MCO, JAX, FLL, GNV, RSW`.

**Periods.**

| Window | Dates | Rationale |
|---|---|---|
| Baseline | 1–13 Sept 2022 | Normal operations, deliberately cut short of the 14 September tropical storm |
| Impact | 25–30 Sept 2022 | Storm approach through immediate aftermath |

**Metrics.** For each non-Florida airport, in each period:
cancellation rate; significant delay rate (arrivals ≥ 60 minutes late, cancelled
flights excluded from the denominator); mean arrival delay in minutes.

**Ranking.** A composite score weighting the two dimensions equally:

```
Disruption Score = (0.5 × Cancellation pp change) + (0.5 × Delay Rate pp change)
```

Percentage-point change is used rather than percentage change so that airports with
different baseline rates remain comparable. Airports with fewer than 20 Florida-connected
flights in the baseline window are excluded.

---

### Key findings

**The ripple landed on small and mid-size regional airports, not on the major hubs.**
The three most disrupted non-Florida airports were Syracuse, Savannah, and Worcester —
none of them a network hub. Airports where Florida service is a large share of thin,
low-frequency route networks had no spare capacity to rebook into, so the disruption
surfaced as outright cancellation rather than absorbed delay.

| Rank | Airport | Cancellation rate | Δ | Significant delay rate | Δ | Avg delay Δ | Score |
|---|---|---|---|---|---|---|---|
| 1 | **SYR** — Syracuse | 0.00% → 64.29% | **+64.29 pp** | 6.45% → 0.00% | −6.45 pp | −12.5 min | 28.92 |
| 2 | **SAV** — Savannah | 0.00% → 41.67% | **+41.67 pp** | 0.00% → 14.29% | +14.29 pp | +35.8 min | 27.98 |
| 3 | **ORH** — Worcester | 0.00% → 33.33% | **+33.33 pp** | 15.38% → 37.50% | **+22.12 pp** | +45.3 min | 27.72 |

**Cancellation acts as a filter on the delay statistic.** Syracuse cancelled roughly
two-thirds of its Florida-connected flights and its significant delay rate fell to
zero — the surviving flights were the operationally robust ones, running through a
network with most of its congestion removed. Reading the delay metric without the
cancellation metric alongside it would suggest Syracuse had a *better* week than normal.

**The three airports were disrupted in structurally different ways.** Syracuse took
almost all of its damage through cancellation. Worcester took it through both channels
at once — a third of flights cancelled *and* the significant delay rate more than
doubled among those that flew, with arrivals averaging 45 minutes later than baseline.
Savannah sat between the two. A single composite score compresses three genuinely
different operational stories, which is why the underlying components are reported here
rather than the rank alone.

**Baseline cancellation rates were zero at all three airports.** These are routes that
simply do not get cancelled in ordinary operations, which is what makes the impact-period
figures meaningful — and also means relative percentage change is undefined. This is the
practical case for reporting percentage-point change on low-baseline metrics.

---

### Limitations

- The 50/50 composite weighting is a judgement call. Weighting cancellations more
  heavily would reshuffle the ranking; the component metrics are published so the
  weighting can be interrogated.
- Small denominators. The 20-flight baseline threshold keeps out the noisiest airports
  but the qualifying set still includes low-volume airports where a handful of
  cancellations moves the rate substantially.
- Association, not attribution. The design compares two time windows; it does not
  isolate Ian from other same-week operational factors.
- The analysis measures the ripple at airports with **direct** Florida connectivity.
  Second-order spillover onto non-Florida routes at the same airports is out of scope.

---

## 👥 Collaboration

This is a collaborative project. The repository also contains analysis notebooks by
other contributors covering different angles on the same warehouse — including the
Florida-side operational impact and the weather-to-disruption relationship. Those
notebooks stand on their own and are worth a look in the `notebooks/` directory.

| Analyst | Analysis Angle |
|---|---|
| Mohamad Haddad | Domestic ripple effect on non-Florida airports |
| — | See `notebooks/` for collaborator analyses |
