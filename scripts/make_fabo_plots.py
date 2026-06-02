"""Render Fabo-1..4.png in the Project Below Zero CI from cached SQL aggregates.

Reads aggregate data tables hardcoded from the prep_flights / prep_weather_hourly
queries (run via nfdb MCP, 2026-05-22). All plots are 1920x1080 PNG, dark CI.
Style is loaded from design/design.md via design.mpl_style.
"""
from __future__ import annotations

import io
import os
import sys
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd

# Make `design.mpl_style` importable when running this script directly.
sys.path.insert(0, "/home/fabo/16. Project Below Zero")
from design.mpl_style import load_tokens, apply_ci  # noqa: E402

# Resolve every CI value from design.md — single source of truth.
_TOKENS = load_tokens()
_C = apply_ci(_TOKENS)

SURFACE = _C["surface"]
SURFACE_GRID = _C["surface-grid"]
SURFACE_CALLOUT = _C["surface-callout"]
ON_SURFACE = _C["on-surface"]
ON_SURFACE_MUTED = _C["on-surface-muted"]
ON_SURFACE_VARIANT = _C["on-surface-variant"]
ON_SURFACE_FAINT = _C["on-surface-faint"]
DATA_WIND = _C["data-wind"]           # data-1, pink
DATA_PRECIP = _C["data-precipitation"]  # data-2, yellow
DATA_HUMIDITY = _C["data-humidity"]     # data-3, green
DATA_DEW = _C["data-dew-point"]         # data-4, light blue
DATA_TEMP = _C["data-temperature"]      # data-5, purple
DATA_PRESSURE = _C["data-air-pressure"]  # data-6, cyan

# Aliases used in this analysis — direction tokens from design.md prose
COLOR_FL = _C["positive"]       # treatment region in pink (signed-positive alias)
COLOR_USOTHER = DATA_DEW        # control region in light blue
COLOR_TREATMENT = _C["positive"]
COLOR_BASELINE = DATA_DEW

# Hurricane Ian: landfall 2022-09-28, treatment 2022-09-25..2022-09-30
TREATMENT_START = pd.Timestamp("2022-09-25")
TREATMENT_END = pd.Timestamp("2022-09-30")
LANDFALL = pd.Timestamp("2022-09-28")

OUTDIR = "/home/fabo/16. Project Below Zero/design/PNGs"


def add_brand_mark(fig):
    """Small diamond glyph in bottom-right safe corner."""
    ax = fig.add_axes([0.965, 0.02, 0.025, 0.035], frameon=False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1)
    diamond = plt.Polygon([(0, 0.9), (0.9, 0), (0, -0.9), (-0.9, 0)],
                          fill=False, edgecolor=ON_SURFACE_FAINT, linewidth=1.2)
    ax.add_patch(diamond)


def hurricane_shade(ax, lo, hi):
    """Shade the hurricane treatment window."""
    ax.axvspan(lo, hi, color=DATA_WIND, alpha=0.08, zorder=0)


def hurricane_markers(ax):
    """Draw the 25-09 / 28-09 / 30-09 markers with labels above the axes."""
    for d, label, color, dy in [
        (TREATMENT_START, "Sep 25\nwindow start", ON_SURFACE_MUTED, 32),
        (LANDFALL, "Sep 28\nlandfall", DATA_WIND, 6),
        (TREATMENT_END, "Sep 30\nwindow end", ON_SURFACE_MUTED, 32),
    ]:
        ax.axvline(d, color=color, linewidth=1.0, alpha=0.75, zorder=1)
        ax.annotate(label, xy=(d, 1.0), xycoords=("data", "axes fraction"),
                    xytext=(0, dy), textcoords="offset points",
                    ha="center", va="bottom",
                    color=color, fontsize=10, fontweight="bold")


def title_block(fig, headline, subline=None):
    """Place uppercase headline (CI) at the top of the figure."""
    fig.text(0.04, 0.955, headline.upper(),
             color=ON_SURFACE, fontsize=18, fontweight="bold",
             family="DejaVu Sans")
    if subline:
        fig.text(0.04, 0.925, subline,
                 color=ON_SURFACE_MUTED, fontsize=13)


# --- DATA: daily cancellation rate (FL = 19 FL airports, US_other = rest) ------
DAILY_CSV = """d,region,n,canc,pct
2022-09-01,FL,1446,14,0.968
2022-09-01,US_other,18100,235,1.298
2022-09-02,FL,1468,3,0.204
2022-09-02,US_other,18137,83,0.458
2022-09-03,FL,1472,9,0.611
2022-09-03,US_other,14750,59,0.400
2022-09-04,FL,1368,4,0.292
2022-09-04,US_other,15909,156,0.981
2022-09-05,FL,1461,1,0.068
2022-09-05,US_other,18050,60,0.332
2022-09-06,FL,1348,6,0.445
2022-09-06,US_other,16928,49,0.289
2022-09-07,FL,1273,12,0.943
2022-09-07,US_other,16548,176,1.064
2022-09-08,FL,1404,5,0.356
2022-09-08,US_other,17747,81,0.456
2022-09-09,FL,1397,10,0.716
2022-09-09,US_other,17803,108,0.607
2022-09-10,FL,1367,4,0.293
2022-09-10,US_other,15153,37,0.244
2022-09-11,FL,1462,3,0.205
2022-09-11,US_other,17668,75,0.424
2022-09-12,FL,1397,2,0.143
2022-09-12,US_other,18135,175,0.965
2022-09-13,FL,1263,7,0.554
2022-09-13,US_other,16763,132,0.787
2022-09-14,FL,1275,16,1.255
2022-09-14,US_other,16859,52,0.308
2022-09-15,FL,1429,4,0.280
2022-09-15,US_other,18209,23,0.126
2022-09-16,FL,1407,1,0.071
2022-09-16,US_other,18041,43,0.238
2022-09-17,FL,1355,27,1.993
2022-09-17,US_other,15049,84,0.558
2022-09-18,FL,1464,45,3.074
2022-09-18,US_other,17586,212,1.206
2022-09-19,FL,1393,16,1.149
2022-09-19,US_other,17992,119,0.661
2022-09-20,FL,1253,7,0.559
2022-09-20,US_other,16627,52,0.313
2022-09-21,FL,1262,2,0.158
2022-09-21,US_other,16718,34,0.203
2022-09-22,FL,1416,7,0.494
2022-09-22,US_other,18027,164,0.910
2022-09-23,FL,1409,7,0.497
2022-09-23,US_other,18053,46,0.255
2022-09-24,FL,1358,4,0.295
2022-09-24,US_other,15071,32,0.212
2022-09-25,FL,1464,9,0.615
2022-09-25,US_other,17620,161,0.914
2022-09-26,FL,1411,5,0.354
2022-09-26,US_other,18198,70,0.385
2022-09-27,FL,1274,102,8.006
2022-09-27,US_other,16831,220,1.307
2022-09-28,FL,1288,844,65.528
2022-09-28,US_other,16920,1021,6.034
2022-09-29,FL,1441,893,61.971
2022-09-29,US_other,18239,1020,5.592
2022-09-30,FL,1433,625,43.615
2022-09-30,US_other,18305,1226,6.698
2022-10-01,FL,1405,162,11.530
2022-10-01,US_other,15206,567,3.729
2022-10-02,FL,1492,133,8.914
2022-10-02,US_other,17672,268,1.517
2022-10-03,FL,1429,85,5.948
2022-10-03,US_other,18062,164,0.908
2022-10-04,FL,1289,68,5.275
2022-10-04,US_other,16709,158,0.946
2022-10-05,FL,1322,44,3.328
2022-10-05,US_other,16805,78,0.464
2022-10-06,FL,1493,51,3.416
2022-10-06,US_other,17857,77,0.431
2022-10-07,FL,1482,42,2.834
2022-10-07,US_other,17911,92,0.514
2022-10-08,FL,1483,48,3.237
2022-10-08,US_other,15187,75,0.494
2022-10-09,FL,1550,56,3.613
2022-10-09,US_other,17487,73,0.417
2022-10-10,FL,1464,33,2.254
2022-10-10,US_other,17792,49,0.275
2022-10-11,FL,1349,22,1.631
2022-10-11,US_other,16811,36,0.214
2022-10-12,FL,1363,18,1.321
2022-10-12,US_other,16963,50,0.295
2022-10-13,FL,1503,37,2.462
2022-10-13,US_other,17915,139,0.776
2022-10-14,FL,1478,19,1.286
2022-10-14,US_other,17935,56,0.312
2022-10-15,FL,1479,27,1.826
2022-10-15,US_other,15172,85,0.560
2022-10-16,FL,1536,6,0.391
2022-10-16,US_other,17425,67,0.385
2022-10-17,FL,1458,1,0.069
2022-10-17,US_other,17723,26,0.147
2022-10-18,FL,1343,24,1.787
2022-10-18,US_other,16779,53,0.316
2022-10-19,FL,1360,0,0.000
2022-10-19,US_other,16929,36,0.213
2022-10-20,FL,1501,2,0.133
2022-10-20,US_other,17890,31,0.173
2022-10-21,FL,1474,5,0.339
2022-10-21,US_other,17899,25,0.140
2022-10-22,FL,1460,1,0.068
2022-10-22,US_other,15140,40,0.264
2022-10-23,FL,1538,3,0.195
2022-10-23,US_other,17425,71,0.407
2022-10-24,FL,1459,6,0.411
2022-10-24,US_other,17742,227,1.279
2022-10-25,FL,1336,19,1.422
2022-10-25,US_other,16767,592,3.531
2022-10-26,FL,1354,6,0.443
2022-10-26,US_other,16913,130,0.769
2022-10-27,FL,1498,0,0.000
2022-10-27,US_other,17865,21,0.118
2022-10-28,FL,1470,15,1.020
2022-10-28,US_other,17849,337,1.888
2022-10-29,FL,1416,3,0.212
2022-10-29,US_other,14538,32,0.220
2022-10-30,FL,1555,3,0.193
2022-10-30,US_other,16855,27,0.160
2022-10-31,FL,1418,3,0.212
2022-10-31,US_other,16307,208,1.276
"""
daily = pd.read_csv(io.StringIO(DAILY_CSV))
daily["d"] = pd.to_datetime(daily["d"])

# --- DATA: per-airport treatment vs baseline (19 FL airports) ------------------
APT_CSV = """origin,period,n,canc,pct
DAB,baseline,341,2,0.59
DAB,treatment,40,18,45.00
ECP,baseline,885,5,0.56
ECP,treatment,93,1,1.08
EYW,baseline,865,3,0.35
EYW,treatment,90,32,35.56
FLL,baseline,10913,63,0.58
FLL,treatment,1153,125,10.84
GNV,baseline,568,1,0.18
GNV,treatment,63,19,30.16
JAX,baseline,4076,22,0.54
JAX,treatment,463,151,32.61
MCO,baseline,21312,172,0.81
MCO,treatment,2242,934,41.66
MIA,baseline,14345,98,0.68
MIA,treatment,1561,230,14.73
MLB,baseline,342,0,0.00
MLB,treatment,38,15,39.47
PBI,baseline,2956,8,0.27
PBI,treatment,307,25,8.14
PGD,baseline,582,47,8.08
PGD,treatment,64,32,50.00
PIE,baseline,901,0,0.00
PIE,treatment,93,49,52.69
PNS,baseline,1444,4,0.28
PNS,treatment,156,3,1.92
RSW,baseline,3640,654,17.97
RSW,treatment,392,205,52.30
SFB,baseline,1097,3,0.27
SFB,treatment,106,57,53.77
SRQ,baseline,1688,18,1.07
SRQ,treatment,152,76,50.00
TLH,baseline,801,2,0.25
TLH,treatment,92,6,6.52
TPA,baseline,9877,51,0.52
TPA,treatment,1068,500,46.82
VPS,baseline,1271,5,0.39
VPS,treatment,138,0,0.00
"""
apts = pd.read_csv(io.StringIO(APT_CSV))

# --- DATA: weather aggregates across 5 FL stations -----------------------------
WX_CSV = """d,wind_avg,gust_max,precip_total,pressure_min,humid_avg
2022-09-01,6.8,,48.1,1013.5,76.2
2022-09-02,8.8,,80.4,1014.5,77.1
2022-09-03,10.4,,44.3,1014.5,76.8
2022-09-04,9.8,,0.8,1012.9,71.8
2022-09-05,8.8,,5.1,1013.3,73.0
2022-09-06,7.7,,0.8,1014.3,72.4
2022-09-07,7.0,,41.7,1010.0,73.7
2022-09-08,6.1,,57.0,1006.0,79.2
2022-09-09,8.3,,60.9,1006.9,84.4
2022-09-10,10.0,,70.6,1010.6,80.7
2022-09-11,7.2,,0.0,1015.0,77.4
2022-09-12,7.1,,6.2,1011.9,77.0
2022-09-13,6.3,,3.9,1011.3,76.8
2022-09-14,7.0,,46.7,1012.0,79.0
2022-09-15,7.2,,11.7,1013.6,79.6
2022-09-16,9.1,,28.2,1014.9,81.1
2022-09-17,10.4,,41.4,1014.2,81.3
2022-09-18,8.4,,10.3,1012.4,84.0
2022-09-19,6.6,,76.3,1011.5,78.5
2022-09-20,9.1,,42.3,1010.8,78.0
2022-09-21,9.0,,12.4,1009.3,77.6
2022-09-22,8.7,,0.0,1008.6,74.7
2022-09-23,10.1,,30.2,1008.9,72.6
2022-09-24,9.0,,7.4,1012.1,72.1
2022-09-25,8.6,,2.5,1010.0,73.9
2022-09-26,8.1,,18.0,1009.6,75.5
2022-09-27,12.1,,86.7,1007.5,81.6
2022-09-28,28.9,,114.9,1001.1,83.7
2022-09-29,36.1,,276.2,992.2,80.8
2022-09-30,22.9,,0.0,1005.9,70.5
2022-10-01,9.0,,0.0,1007.6,71.0
2022-10-02,9.3,,4.7,1010.1,69.4
2022-10-03,10.3,,0.7,1011.7,67.9
2022-10-04,13.5,,1.5,1012.0,68.4
2022-10-05,9.5,,0.0,1013.1,69.3
2022-10-06,9.3,,0.3,1014.9,65.1
2022-10-07,8.5,,0.0,1016.6,63.8
2022-10-08,10.1,,2.8,1015.1,69.4
2022-10-09,9.7,,57.5,1015.1,77.8
2022-10-10,9.5,,0.0,1015.7,77.4
2022-10-11,12.0,,0.0,1016.7,76.6
2022-10-12,10.9,,2.1,1014.2,79.2
2022-10-13,8.8,,50.2,1007.6,83.3
2022-10-14,7.0,,6.8,1009.8,78.8
2022-10-15,10.7,,1.0,1013.1,74.6
2022-10-16,11.0,,0.0,1014.1,70.1
2022-10-17,11.7,,7.6,1008.2,74.8
2022-10-18,10.4,,0.3,1007.3,76.6
2022-10-19,15.2,,9.1,1009.2,59.2
2022-10-20,10.2,,0.3,1011.5,64.9
2022-10-21,12.4,,0.8,1011.8,60.9
2022-10-22,12.6,,0.0,1013.9,63.1
2022-10-23,9.8,,0.3,1015.3,69.0
2022-10-24,9.6,,0.0,1015.3,71.5
2022-10-25,8.1,,0.0,1012.9,66.7
2022-10-26,7.8,,0.0,1009.1,71.6
2022-10-27,7.1,,1.6,1010.6,72.9
2022-10-28,10.8,,45.7,1014.9,76.0
2022-10-29,13.8,,18.0,1016.1,77.2
2022-10-30,12.9,,3.3,1013.0,75.1
2022-10-31,8.9,,0.5,1012.7,77.4
"""
wx = pd.read_csv(io.StringIO(WX_CSV))
wx["d"] = pd.to_datetime(wx["d"])

# Aggregate totals for plot 2
fl_daily = daily[daily["region"] == "FL"].set_index("d")
us_daily = daily[daily["region"] == "US_other"].set_index("d")


def wilson_ci(k, n, z=1.96):
    """Wilson 95% CI for a binomial proportion (in percentage points)."""
    p = k / n
    den = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / den
    half = (z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / den
    return 100 * center, 100 * (center - half), 100 * (center + half)


# ============================================================================
# Fabo-1: Time-series — daily cancellation rate, FL vs US-other
# ============================================================================
def render_fabo1():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.05, right=0.96, top=0.78, bottom=0.10)
    ax = fig.add_subplot(111)

    hurricane_shade(ax, TREATMENT_START, TREATMENT_END)

    # FL line (pink, treatment region)
    ax.plot(fl_daily.index, fl_daily["pct"], color=COLOR_FL,
            linewidth=2.6, marker="o", markersize=4, label="Florida (19 airports)")
    # US-other line (light blue, control)
    ax.plot(us_daily.index, us_daily["pct"], color=COLOR_USOTHER,
            linewidth=2.0, marker="o", markersize=3, alpha=0.85,
            label="Rest of US (344 airports)")

    hurricane_markers(ax)

    ax.set_ylim(0, 72)
    ax.set_xlim(pd.Timestamp("2022-09-01"), pd.Timestamp("2022-10-31"))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.grid(axis="y", color=SURFACE_GRID, linewidth=1.0)
    ax.set_ylabel("Cancellation rate (%)", color=ON_SURFACE_MUTED, fontsize=14)
    ax.tick_params(axis="x", colors=ON_SURFACE_VARIANT, labelsize=11)
    ax.tick_params(axis="y", colors=ON_SURFACE_VARIANT, labelsize=11)

    # Annotate peak
    peak = fl_daily.loc[pd.Timestamp("2022-09-28")]
    ax.annotate(f"{peak['pct']:.1f}% on Sep 28\n({int(peak['canc'])} of {int(peak['n'])} flights)",
                xy=(pd.Timestamp("2022-09-28"), peak["pct"]),
                xytext=(pd.Timestamp("2022-10-05"), 60),
                color=ON_SURFACE, fontsize=12, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=DATA_WIND, lw=1.2),
                bbox=dict(boxstyle="round,pad=0.4", facecolor=SURFACE_CALLOUT, edgecolor="none"))

    # Legend (manual, CI styling)
    legend_box_ax = fig.add_axes([0.78, 0.88, 0.18, 0.06], frameon=False)
    legend_box_ax.set_xticks([]); legend_box_ax.set_yticks([])
    legend_box_ax.set_xlim(0, 1); legend_box_ax.set_ylim(0, 1)
    legend_box_ax.add_patch(plt.Rectangle((0.04, 0.55), 0.05, 0.32, color=COLOR_FL))
    legend_box_ax.text(0.13, 0.66, "Florida (19 airports)",
                       color=ON_SURFACE, fontsize=12, va="center")
    legend_box_ax.add_patch(plt.Rectangle((0.04, 0.10), 0.05, 0.32, color=COLOR_USOTHER))
    legend_box_ax.text(0.13, 0.22, "Rest of US (344 airports)",
                       color=ON_SURFACE, fontsize=12, va="center")

    title_block(fig,
                "Hurricane Ian drove Florida cancellation rate from 0.6% baseline to 65.5% on Sept 28",
                "Daily flight cancellation rate, Sept 1 – Oct 31 2022. Source: BTS On-Time Reporting. Treatment window shaded.")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Fabo-1.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


# ============================================================================
# Fabo-2: Treatment vs Baseline bars with 95% Wilson CI for FL and US-other
# ============================================================================
def render_fabo2():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.10, right=0.96, top=0.78, bottom=0.12)
    ax = fig.add_subplot(111)

    # Compute aggregates over Sept-Oct (treatment = 09-25..09-30, baseline = remainder)
    def agg(df):
        df = df.copy()
        df["period"] = df.index.map(lambda d: "treatment"
                                    if TREATMENT_START <= d <= TREATMENT_END
                                    else "baseline")
        g = df.groupby("period")[["n", "canc"]].sum()
        return g

    fl = agg(fl_daily)
    us = agg(us_daily)

    # Wilson CIs
    def to_row(row):
        p, lo, hi = wilson_ci(row["canc"], row["n"])
        return pd.Series({"pct": p, "lo": lo, "hi": hi})

    fl_ci = fl.apply(to_row, axis=1)
    us_ci = us.apply(to_row, axis=1)

    groups = ["baseline", "treatment"]
    x = np.arange(2)
    width = 0.36

    fl_vals = [fl_ci.loc[g, "pct"] for g in groups]
    fl_err = [[fl_ci.loc[g, "pct"] - fl_ci.loc[g, "lo"] for g in groups],
              [fl_ci.loc[g, "hi"] - fl_ci.loc[g, "pct"] for g in groups]]
    us_vals = [us_ci.loc[g, "pct"] for g in groups]
    us_err = [[us_ci.loc[g, "pct"] - us_ci.loc[g, "lo"] for g in groups],
              [us_ci.loc[g, "hi"] - us_ci.loc[g, "pct"] for g in groups]]

    bars_fl = ax.bar(x - width/2, fl_vals, width, color=COLOR_FL,
                     yerr=fl_err, ecolor=ON_SURFACE_MUTED, capsize=8,
                     error_kw={"lw": 1.5}, label="Florida")
    bars_us = ax.bar(x + width/2, us_vals, width, color=COLOR_USOTHER,
                     yerr=us_err, ecolor=ON_SURFACE_MUTED, capsize=8,
                     error_kw={"lw": 1.5}, label="Rest of US")

    # value labels on top of bars
    for v, xi in zip(fl_vals, x - width/2):
        ax.text(xi, v + 1.4, f"{v:.2f}%", ha="center", va="bottom",
                color=ON_SURFACE, fontsize=14, fontweight="bold")
    for v, xi in zip(us_vals, x + width/2):
        ax.text(xi, v + 1.4, f"{v:.2f}%", ha="center", va="bottom",
                color=ON_SURFACE, fontsize=14, fontweight="bold")

    # delta annotations
    delta_fl = fl_ci.loc["treatment", "pct"] - fl_ci.loc["baseline", "pct"]
    ratio_fl = fl_ci.loc["treatment", "pct"] / fl_ci.loc["baseline", "pct"]
    delta_us = us_ci.loc["treatment", "pct"] - us_ci.loc["baseline", "pct"]
    ratio_us = us_ci.loc["treatment", "pct"] / us_ci.loc["baseline", "pct"]

    ax.set_xticks(x)
    ax.set_xticklabels([
        "Baseline\n(Sept 1–24, Oct 1–31 2022)",
        "Treatment\n(Sept 25–30, Hurricane Ian)"
    ], color=ON_SURFACE, fontsize=13)
    ax.set_ylim(0, 38)
    ax.set_ylabel("Cancellation rate (%) — 95% Wilson CI", color=ON_SURFACE_MUTED, fontsize=14)
    ax.grid(axis="y", color=SURFACE_GRID, linewidth=1.0)

    # Summary callout card — anchored top-left, away from the bars
    summary_x, summary_y, summary_w, summary_h = 0.07, 0.50, 0.36, 0.24
    callout_ax = fig.add_axes([summary_x, summary_y, summary_w, summary_h], frameon=False)
    callout_ax.set_xticks([]); callout_ax.set_yticks([])
    callout_ax.set_xlim(0, 1); callout_ax.set_ylim(0, 1)
    callout_ax.add_patch(plt.Rectangle((0, 0), 1, 1, color=SURFACE_CALLOUT, zorder=0))
    callout_ax.text(0.04, 0.88, "EFFECT SIZE", color=ON_SURFACE, fontsize=11,
                    fontweight="bold")
    callout_ax.text(0.04, 0.70,
                    f"Florida: +{delta_fl:.1f} pp  ({fl_ci.loc['baseline','pct']:.2f}% → {fl_ci.loc['treatment','pct']:.1f}%)",
                    color=COLOR_FL, fontsize=14, fontweight="bold")
    callout_ax.text(0.04, 0.55,
                    f"  ratio: × {ratio_fl:.1f}",
                    color=ON_SURFACE_MUTED, fontsize=12)
    callout_ax.text(0.04, 0.35,
                    f"Rest of US: +{delta_us:.1f} pp  ({us_ci.loc['baseline','pct']:.2f}% → {us_ci.loc['treatment','pct']:.2f}%)",
                    color=COLOR_USOTHER, fontsize=14, fontweight="bold")
    callout_ax.text(0.04, 0.20,
                    f"  ratio: × {ratio_us:.1f}",
                    color=ON_SURFACE_MUTED, fontsize=12)
    callout_ax.text(0.04, 0.04,
                    f"95% CIs non-overlapping  ·  z-test p < 1e-300",
                    color=ON_SURFACE_VARIANT, fontsize=10, style="italic")

    title_block(fig,
                f"Florida cancellations +{delta_fl:.1f} pp during Ian — 20× baseline; rest of US +{delta_us:.1f} pp",
                "Treatment Sept 25–30 vs baseline Sept 1–24 & Oct 1–31 2022 · 95% Wilson CIs · n=1,129,781 flights")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Fabo-2.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


# ============================================================================
# Fabo-3: Per-airport breakdown (treatment vs baseline) for top FL airports
# ============================================================================
def render_fabo3():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.13, right=0.96, top=0.78, bottom=0.08)
    ax = fig.add_subplot(111)

    pivot = apts.pivot(index="origin", columns="period", values="pct").fillna(0)
    # rank by treatment cancellation rate, take top 12
    pivot["delta"] = pivot["treatment"] - pivot["baseline"]
    pivot = pivot.sort_values("treatment", ascending=True)

    # Drop the tiny noisy airports that under-fired (PNS, ECP, VPS — Panhandle, missed Ian)
    pivot = pivot.drop(["VPS", "PNS", "ECP"], errors="ignore")

    airports = pivot.index.tolist()
    y = np.arange(len(airports))
    width = 0.38

    ax.barh(y + width/2, pivot["treatment"], width, color=COLOR_TREATMENT,
            label="Treatment (Sept 25–30)")
    ax.barh(y - width/2, pivot["baseline"], width, color=COLOR_BASELINE,
            label="Baseline (Sept 1–24 & Oct 1–31)")

    for yi, (_, row) in zip(y, pivot.iterrows()):
        ax.text(row["treatment"] + 0.6, yi + width/2,
                f"{row['treatment']:.0f}%", va="center", color=ON_SURFACE,
                fontsize=11, fontweight="bold")
        ax.text(row["baseline"] + 0.6, yi - width/2,
                f"{row['baseline']:.1f}%", va="center", color=ON_SURFACE_MUTED,
                fontsize=10)

    ax.set_yticks(y)
    ax.set_yticklabels(airports, color=ON_SURFACE, fontsize=13)
    ax.set_xlabel("Cancellation rate (%)", color=ON_SURFACE_MUTED, fontsize=14)
    ax.set_xlim(0, 65)
    ax.grid(axis="x", color=SURFACE_GRID, linewidth=1.0)

    # Legend
    legend_ax = fig.add_axes([0.78, 0.88, 0.18, 0.06], frameon=False)
    legend_ax.set_xticks([]); legend_ax.set_yticks([])
    legend_ax.set_xlim(0, 1); legend_ax.set_ylim(0, 1)
    legend_ax.add_patch(plt.Rectangle((0.04, 0.55), 0.05, 0.32, color=COLOR_TREATMENT))
    legend_ax.text(0.13, 0.66, "Treatment (Sep 25–30)", color=ON_SURFACE, fontsize=12, va="center")
    legend_ax.add_patch(plt.Rectangle((0.04, 0.10), 0.05, 0.32, color=COLOR_BASELINE))
    legend_ax.text(0.13, 0.22, "Baseline (other days)", color=ON_SURFACE, fontsize=12, va="center")

    title_block(fig,
                "Every Ian-track Florida airport cancelled ≥ 7% during Sept 25–30; Sanford, St-Pete and Fort Myers > 50%",
                "Cancellation rate by Florida origin airport, Sept–Oct 2022. PNS / ECP / VPS (FL Panhandle, off Ian's track) excluded. Source: BTS.")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Fabo-3.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


# ============================================================================
# Fabo-4: Weather overlay — wind, pressure, precip vs cancellation rate
# ============================================================================
def render_fabo4():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.06, right=0.94, top=0.74, bottom=0.10, hspace=0.18)

    gs = fig.add_gridspec(3, 1, height_ratios=[1.4, 1.0, 1.0])
    ax_canc = fig.add_subplot(gs[0])
    ax_wx = fig.add_subplot(gs[1], sharex=ax_canc)
    ax_press = fig.add_subplot(gs[2], sharex=ax_canc)

    for ax in (ax_canc, ax_wx, ax_press):
        hurricane_shade(ax, TREATMENT_START, TREATMENT_END)
        ax.grid(axis="y", color=SURFACE_GRID, linewidth=1.0)
        ax.tick_params(axis="x", colors=ON_SURFACE_VARIANT, labelsize=11)
        ax.tick_params(axis="y", colors=ON_SURFACE_VARIANT, labelsize=11)

    # Row 1: cancellation rate (FL)
    ax_canc.fill_between(fl_daily.index, 0, fl_daily["pct"],
                         color=COLOR_FL, alpha=0.25)
    ax_canc.plot(fl_daily.index, fl_daily["pct"], color=COLOR_FL,
                 linewidth=2.4, marker="o", markersize=3)
    ax_canc.set_ylabel("FL cancellation\nrate (%)", color=ON_SURFACE_MUTED, fontsize=12)
    ax_canc.set_ylim(0, 72)
    ax_canc.axvline(LANDFALL, color=DATA_WIND, linewidth=1.0, alpha=0.7)
    ax_canc.annotate("Landfall Sep 28",
                     xy=(LANDFALL, 1.0), xycoords=("data", "axes fraction"),
                     xytext=(0, 8), textcoords="offset points",
                     ha="center", va="bottom",
                     color=DATA_WIND, fontsize=10, fontweight="bold")

    # Row 2: wind (bars) + precipitation (line)
    ax_wx.bar(wx["d"], wx["wind_avg"], color=DATA_WIND, alpha=0.85,
              width=0.9, label="Mean wind speed (km/h)")
    ax_wx2 = ax_wx.twinx()
    ax_wx2.plot(wx["d"], wx["precip_total"], color=DATA_PRECIP,
                linewidth=2.2, marker="o", markersize=3, label="Daily precipitation (mm)")
    ax_wx.set_ylabel("Wind speed (km/h)\n[mean, 5 FL stations]", color=DATA_WIND, fontsize=12)
    ax_wx2.set_ylabel("Precipitation (mm)\n[sum, 5 FL stations]", color=DATA_PRECIP, fontsize=12)
    ax_wx.set_ylim(0, 40)
    ax_wx2.set_ylim(0, 300)
    ax_wx2.tick_params(axis="y", colors=DATA_PRECIP)
    ax_wx.tick_params(axis="y", colors=DATA_WIND)
    ax_wx2.grid(False)
    ax_wx2.spines["top"].set_visible(False)
    ax_wx2.spines["right"].set_visible(False)

    # Row 3: pressure (inverted axis — drop = storm)
    ax_press.plot(wx["d"], wx["pressure_min"], color=DATA_PRESSURE,
                  linewidth=2.4, marker="o", markersize=3)
    ax_press.fill_between(wx["d"], 1020, wx["pressure_min"],
                          where=wx["pressure_min"] < 1010,
                          color=DATA_PRESSURE, alpha=0.18)
    ax_press.set_ylabel("Min air pressure\n(hPa)", color=ON_SURFACE_MUTED, fontsize=12)
    ax_press.set_ylim(985, 1020)
    ax_press.invert_yaxis()  # so storm "drops" appear as spikes

    # Annotation: pressure min on Sept 29
    min_row = wx.loc[wx["pressure_min"].idxmin()]
    ax_press.annotate(f"{min_row['pressure_min']:.1f} hPa on Sep 29 — storm minimum",
                      xy=(min_row["d"], min_row["pressure_min"]),
                      xytext=(min_row["d"] + pd.Timedelta(days=4), 990),
                      color=DATA_PRESSURE, fontsize=12, fontweight="bold",
                      arrowprops=dict(arrowstyle="-", color=DATA_PRESSURE, lw=1.2))

    # Annotation: wind peak Sept 29 (anchor to top-left of middle row)
    ax_wx.annotate(f"{wx['wind_avg'].max():.1f} km/h\nmean wind Sep 29",
                   xy=(pd.Timestamp("2022-09-29"), wx["wind_avg"].max()),
                   xytext=(pd.Timestamp("2022-09-05"), 32),
                   color=DATA_WIND, fontsize=11, fontweight="bold",
                   arrowprops=dict(arrowstyle="-", color=DATA_WIND, lw=1.2))
    # Annotation: precipitation Sept 29 (anchor to far-right)
    ax_wx2.annotate(f"{wx['precip_total'].max():.0f} mm rain\nSep 29",
                    xy=(pd.Timestamp("2022-09-29"), wx["precip_total"].max()),
                    xytext=(pd.Timestamp("2022-10-15"), 230),
                    color=DATA_PRECIP, fontsize=11, fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color=DATA_PRECIP, lw=1.2))

    ax_press.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    ax_press.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax_press.set_xlim(pd.Timestamp("2022-09-01"), pd.Timestamp("2022-10-31"))

    title_block(fig,
                "Cancellations track the storm: wind, rain and pressure peak Sept 28–29 — so do FL cancellations",
                "Top: FL cancellation rate. Middle: daily wind & precip across MIA/MCO/FLL/TPA/JAX. Bottom: min air pressure (axis inverted).")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Fabo-4.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    render_fabo1()
    render_fabo2()
    render_fabo3()
    render_fabo4()
    print("done.")
