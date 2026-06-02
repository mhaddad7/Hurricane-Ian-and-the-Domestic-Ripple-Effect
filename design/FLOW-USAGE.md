# Flow Usage Guide

## How to use

Paste the full contents of `design/design.md` into the Flow system context (or attach the file). In the user prompt, describe **only the scene** — chart type, variables, data points, annotation copy. Do **not** restate colors, typography, spacing, or layout; those come from `design.md` and Flow will resolve every token automatically. Render at 1920×1080 (16:9).

Each prompt below regenerates one of the existing PNGs in the Project Below Zero dark CI. Drop the prompt into Flow alongside `design.md`.

## Batch 1 — Original 5 slides

### Mo 1.png

> Scene: Cancellation Rate — Baseline vs. Hurricane Ian Impact Period, Top 3 Most Disrupted Non-Florida Airports. Chart type: grouped vertical bar chart, 2 series (Baseline Sept 1–13, Impact Sept 25–30), 3 groups (GNV Gainesville, SYR Syracuse, SAV Savannah). Data points: GNV 0.0% vs 33.3% (+33.33pp); SYR 0.0% vs 64.3% (+64.29pp); SAV 0.0% vs 41.7% (+41.67pp). Y-axis: Cancellation Rate (%). Annotations: per-group leader-line callout printing the percentage-point delta above each impact bar. Legend top-right with two swatches: Baseline (use `data-4`, light blue) and Impact (use `data-1`, pink). No summary card; this is a single-chart slide.

### Mo 2.png

> Scene: Significant Delay Rate — Baseline vs. Hurricane Ian Impact Period, Top 3 Most Disrupted Non-Florida Airports. Chart type: grouped vertical bar chart, 2 series, 3 groups (GNV, SYR, SAV). Data points: GNV 0.0% vs 25.0% (+25.0pp); SYR 6.5% vs 0.0% (-6.45pp); SAV 0.0% vs 14.3% (+14.29pp). Y-axis: Significant Delay Rate (%) — Arrivals ≥ 60 min late. Annotations: leader-line callout per impact bar with the pp delta; SYR shows a negative delta — render that callout with the `negative` (cyan) token. Legend top-right: Baseline (`data-4` light blue) and Impact (`data-1` pink). No summary card.

### Natalia 1.png

> Scene: Point-biserial correlation — weather variables vs. flight cancellation. Chart type: 6-row data table with a single heatmap cell on the Correlation column. Columns: Weather variable, Correlation (r), p-value, Sample size (n), Relationship. Rows (top → bottom): Air pressure (hPa) | −0.415 | <0.001 | 67,010 | Moderate negative; Temperature (°C) | −0.106 | <0.001 | 67,010 | Weak negative; Dew point (°C) | −0.029 | <0.001 | 67,010 | Very weak negative; Humidity (%) | +0.093 | <0.001 | 67,010 | Very weak positive; Precipitation (mm) | +0.188 | <0.001 | 64,029 | Weak positive; Wind speed (km/h) | +0.422 | <0.001 | 67,010 | Moderate positive. The Correlation cell is filled with the row's variable color from the fixed mapping (air-pressure cyan → dew-point light-blue → temperature purple → humidity green → precipitation yellow → wind-speed pink); cell opacity scales with |r|.

### Natalia 2.png

> Scene: Daily Flight Cancellation Rate — Florida airports (MIA, MCO, FLL, TPA, JAX), September–October 2022. Chart type: vertical time-series bar chart, ~63 daily bars on the x-axis (Aug 29 to Oct 31). Two series by color: Hurricane Ian window (Sept 26–Oct 2) rendered in `data-1` pink; all other days rendered in `data-4` light blue at full saturation. Y-axis: Cancellation rate (%), 0–80. Peak: Sept 27/28 at ~68%. Annotation: a leader-line callout above the peak bar reading "Hurricane Ian peak: 68%" in `annotation-emphasis`. A faint vertical band shading the Hurricane Ian window (5% opacity `data-1`) sits behind those bars. Legend top-left: two swatches matching the series.

### Natalia 3.png

> Scene: Weather variables vs. flight cancellation. Chart type: horizontal bar chart, signed values, 6 rows on a single zero axis. Rows (top → bottom): Wind speed (km/h) +0.422 | `data-1` pink; Precipitation (mm) +0.188 | `data-2` yellow; Humidity (%) +0.093 | `data-3` green; Dew point (°C) −0.029 | `data-4` light blue; Temperature (°C) −0.106 | `data-5` purple; Air pressure (hPa) −0.415 | `data-6` cyan. X-axis: Correlation with flight cancellation, range −0.5 to +0.5. Zero axis rendered in `on-surface-muted`. Annotations: an `annotation-emphasis` callout pointing to the wind-speed bar reading "HIGHEST POSITIVE CORRELATION" in pink; an `annotation-emphasis` callout pointing to the air-pressure bar reading "HIGHEST NEGATIVE CORRELATION" in cyan. Mini-chart inset top-right titled "HISTORICAL CORRELATION DATA 2018–2021 AVG" with the same horizontal-bar layout. Summary card mid-left titled "SUMMARY ANALYSIS" listing the four most significant findings with hue-tagged variable names. Legend bottom-right titled "WEATHER VARIABLES KEY" with all six swatches in row order.

## Batch 2 — Additional slides (added 2026-05-22)

### Fabo-1.png · Fabo-2.png · Fabo-3.png · Fabo-4.png

These four slides are **not Flow-rendered**. They are real data plots from the Hurricane Ian impact analysis and are rendered programmatically by `scripts/make_fabo_plots.py` using `design/mpl_style.py` (which loads tokens directly from `design.md`). To regenerate after a CI change:

```bash
python3 scripts/make_fabo_plots.py
```

The script writes `design/PNGs/Fabo-1.png` through `Fabo-4.png` at 1920×1080. Data values are sourced from `below_zero.prep_flights` / `below_zero.prep_weather_hourly` and inlined as CSV constants in the script — re-running is deterministic.

### Mo 3.png · Natali-S-0.png · Natali-S-2.png

These three slides are **not Flow-rendered**. The original source notebooks were not in the repo (matplotlib 3.10.8 per Mo 3 PNG metadata), so the data has been **re-derived directly from `below_zero.prep_flights` and `below_zero.prep_weather_hourly`** and the script (`scripts/make_team_plots.py`) is checked in. Methodology is documented inline. To regenerate:

```bash
python3 scripts/make_team_plots.py
```

Honesty notes on the re-derivation:

- **Mo 3** — The three highlighted markers (GNV / SYR / SAV) use Mo 1's / Mo 2's published values verbatim and are byte-faithful to those slides. The gray bubble cloud (49 airports) was derived fresh from the DB using the convention: non-FL origin, FL-bound dest (any of MIA/MCO/FLL/TPA/JAX), n_base ≥ 20 baseline flights (Sept 1–13). Mo's original cloud may differ in airport set or filter threshold; if the originating notebook resurfaces, swap the `MO3_CLOUD_CSV` block.
- **Natali-S-0** — Disruption score is operationalised as `daily_cancellation_rate` (decimal, 0..1), colorbar capped at 0.4 to preserve visual contrast. Original score formula was not specified by the image; if Natalia defined it differently (e.g., normalized by baseline, or a composite of delay + cancel), update the `rate` column accordingly.
- **Natali-S-2** — Recovery point is operationalised as the first day after the hurricane window where 3 consecutive days had cancellation rate ≤ max(3 × control-period mean, 1% absolute). Computed values: TPA → Oct 03, MCO → Oct 03, JAX → Oct 02, FLL → Oct 03, MIA → Oct 04. Original threshold definition was partially specified in the title only; if Natalia used a different rule, update `compute_recovery_point()` in the script.
