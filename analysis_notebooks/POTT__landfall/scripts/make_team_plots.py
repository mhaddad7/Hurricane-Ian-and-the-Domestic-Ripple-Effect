"""Re-render Mo 3, Natali-S-0 and Natali-S-2 in the Project Below Zero CI.

Source notebooks for these three are not in this repo; data is re-derived
from `below_zero.prep_flights` (nfdb MCP, 2026-05-22) so the methodology is
audit-able inline. For Mo 3 the three highlighted airports (GNV / SYR / SAV)
use the exact published values from Mo 1 / Mo 2 to stay byte-faithful to
those slides; the gray bubble cloud is derived fresh from the DB.
"""
from __future__ import annotations

import io
import os
import sys
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

repo_root = os.path.abspath(
    os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir)
)
sys.path.insert(0, repo_root)
from analysis_notebooks.design.mpl_style import load_tokens, apply_ci  # noqa: E402

_TOKENS = load_tokens()
_C = apply_ci(_TOKENS)

# Bind palette
SURFACE = _C["surface"]
SURFACE_GRID = _C["surface-grid"]
SURFACE_CALLOUT = _C["surface-callout"]
ON_SURFACE = _C["on-surface"]
ON_SURFACE_MUTED = _C["on-surface-muted"]
ON_SURFACE_VARIANT = _C["on-surface-variant"]
ON_SURFACE_FAINT = _C["on-surface-faint"]
DATA_WIND = _C["data-wind"]
DATA_PRECIP = _C["data-precipitation"]
DATA_HUMIDITY = _C["data-humidity"]
DATA_DEW = _C["data-dew-point"]
DATA_TEMP = _C["data-temperature"]
DATA_PRESSURE = _C["data-air-pressure"]

OUTDIR = "/home/fabo/16. Project Below Zero/design/PNGs"

TREATMENT_START = pd.Timestamp("2022-09-25")
TREATMENT_END = pd.Timestamp("2022-09-30")
LANDFALL = pd.Timestamp("2022-09-28")
CONTROL_START = pd.Timestamp("2022-09-01")
CONTROL_END = pd.Timestamp("2022-09-13")


def add_brand_mark(fig):
    """Diamond glyph bottom-right."""
    ax = fig.add_axes([0.965, 0.02, 0.025, 0.035], frameon=False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1)
    diamond = plt.Polygon([(0, 0.9), (0.9, 0), (0, -0.9), (-0.9, 0)],
                          fill=False, edgecolor=ON_SURFACE_FAINT, linewidth=1.2)
    ax.add_patch(diamond)


def title_block(fig, headline, subline=None):
    """Uppercase headline + muted subtitle, top-left."""
    fig.text(0.04, 0.955, headline.upper(),
             color=ON_SURFACE, fontsize=18, fontweight="bold")
    if subline:
        fig.text(0.04, 0.925, subline,
                 color=ON_SURFACE_MUTED, fontsize=13)


# ============================================================================
# Mo 3 — Non-FL airports with FL connectivity, cancellation Δ vs delay Δ
# ============================================================================
# Data: cancellation rate (treatment Sept 25-30 vs baseline Sept 1-13) for
# FL-bound flights only, from each non-FL origin airport. Same convention as
# Mo 1 / Mo 2. The 3 highlighted markers use Mo's published values verbatim;
# the gray cloud is derived fresh (per DB query, filter: n_base >= 20).
MO3_CLOUD_CSV = """origin,n_base,n_treat,canc_base,canc_treat,dly_base,dly_treat
ISP,47,24,2.128,45.833,8.696,0.000
PVD,73,31,0.000,41.935,8.219,0.000
BUF,73,31,0.000,41.935,8.219,11.111
MKE,55,29,0.000,41.379,3.636,5.882
CLE,146,72,0.685,38.889,4.828,13.636
MCI,107,50,0.000,38.000,6.542,6.452
IND,121,54,0.000,35.185,5.785,8.571
HPN,78,36,1.282,36.111,1.299,4.348
BQN,47,23,0.000,34.783,6.383,6.667
STL,169,74,0.592,35.135,7.738,4.167
CMH,131,60,0.000,33.333,5.344,7.500
IAD,153,72,0.000,33.333,3.268,0.000
CVG,110,53,0.909,33.962,4.587,0.000
MDW,250,118,0.000,33.051,7.600,1.266
MSP,117,52,0.000,32.692,1.709,5.714
PIT,115,51,0.870,33.333,7.895,0.000
DCA,495,226,0.404,31.858,6.491,12.338
BNA,322,152,1.863,32.895,6.646,3.922
CLT,520,242,0.000,30.992,5.192,5.988
DAL,181,89,1.657,32.584,13.483,10.000
SLC,125,52,0.000,30.769,5.600,2.778
DEN,367,174,0.272,31.034,7.377,6.667
HOU,203,96,0.985,31.250,6.468,1.515
SJU,431,184,0.232,30.435,6.977,6.250
PHX,124,60,0.000,30.000,8.871,2.381
SDF,58,24,3.448,33.333,3.571,6.250
PHL,463,213,0.216,30.047,5.411,8.054
AUS,249,121,2.811,32.231,7.025,4.878
BDL,133,60,0.752,30.000,6.818,2.381
RDU,208,97,0.962,29.897,7.282,7.353
SAT,54,23,1.852,30.435,7.547,6.250
BWI,524,237,0.954,29.536,6.551,8.383
DFW,519,242,0.963,28.926,8.171,5.814
ORD,493,227,0.000,27.753,6.694,10.366
BOS,472,211,0.636,27.962,5.757,5.263
LAS,165,77,0.000,27.273,4.242,10.714
SEA,134,59,0.000,27.119,2.239,4.651
ACY,70,30,0.000,26.667,4.286,0.000
MSY,230,113,0.000,25.664,8.261,9.524
EWR,632,283,0.316,25.795,7.302,8.571
DTW,296,131,0.000,25.191,2.027,4.082
MEM,47,24,0.000,25.000,6.383,0.000
ATL,1052,519,0.000,24.277,5.513,6.361
LGA,685,334,0.000,24.251,4.526,10.672
JFK,732,334,0.273,23.653,7.945,12.941
IAH,366,177,0.273,23.164,8.493,5.882
SFO,115,52,0.000,21.154,6.957,7.317
LAX,289,130,0.000,20.000,2.422,7.692
RIC,63,28,0.000,17.857,3.175,13.043
STT,53,22,3.774,9.091,13.725,5.000
"""

# Published values from Mo 1 (cancellation) and Mo 2 (significant delay).
# Baseline window for these reads Sept 1–13 in Mo's slides; deltas inclusive
# of his rounding. Used verbatim for the three highlighted markers.
MO3_HIGHLIGHTS = pd.DataFrame([
    {"origin": "GNV", "city": "Gainesville",  "rank": 1,
     "canc_base": 0.0,  "canc_treat": 33.33, "dly_base": 0.0,  "dly_treat": 25.00,
     "n_base": 134},                                       # n_base from DB query
    {"origin": "SYR", "city": "Syracuse",     "rank": 2,
     "canc_base": 0.0,  "canc_treat": 64.29, "dly_base": 6.45, "dly_treat": 0.00,
     "n_base": 477},
    {"origin": "SAV", "city": "Savannah",     "rank": 3,
     "canc_base": 0.0,  "canc_treat": 41.67, "dly_base": 0.0,  "dly_treat": 14.29,
     "n_base": 627},
])
MO3_HIGHLIGHTS["canc_delta"] = MO3_HIGHLIGHTS["canc_treat"] - MO3_HIGHLIGHTS["canc_base"]
MO3_HIGHLIGHTS["dly_delta"]  = MO3_HIGHLIGHTS["dly_treat"]  - MO3_HIGHLIGHTS["dly_base"]


def render_mo3():
    cloud = pd.read_csv(io.StringIO(MO3_CLOUD_CSV))
    cloud["canc_delta"] = cloud["canc_treat"] - cloud["canc_base"]
    cloud["dly_delta"]  = cloud["dly_treat"]  - cloud["dly_base"]
    # Drop the highlighted three from the cloud (they're rendered separately).
    cloud = cloud[~cloud["origin"].isin(MO3_HIGHLIGHTS["origin"])]

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.06, right=0.97, top=0.78, bottom=0.10)
    ax = fig.add_subplot(111)

    # tonal grid
    ax.axhline(0, color=ON_SURFACE_MUTED, linewidth=1.0, alpha=0.6, zorder=1)
    ax.axvline(0, color=ON_SURFACE_MUTED, linewidth=1.0, alpha=0.6, zorder=1)
    ax.grid(axis="both", color=SURFACE_GRID, linewidth=1.0)

    # gray cloud — bubble area proportional to baseline volume
    sizes_cloud = np.sqrt(cloud["n_base"]) * 12
    ax.scatter(cloud["canc_delta"], cloud["dly_delta"],
               s=sizes_cloud,
               facecolor=ON_SURFACE_FAINT, edgecolor=ON_SURFACE_VARIANT,
               linewidth=0.5, alpha=0.55, zorder=3,
               label="Other qualifying airports")

    # highlighted top-3 markers
    highlight_colors = [DATA_WIND, DATA_PRECIP, DATA_HUMIDITY]   # rank 1/2/3 → pink/yellow/green
    for (_, row), color in zip(MO3_HIGHLIGHTS.iterrows(), highlight_colors):
        s = max(np.sqrt(row["n_base"]) * 12, 200)
        ax.scatter(row["canc_delta"], row["dly_delta"],
                   s=s, facecolor=color, edgecolor=ON_SURFACE, linewidth=1.4,
                   alpha=0.95, zorder=5)
        ax.annotate(f"#{int(row['rank'])} {row['origin']}\n{row['city']}",
                    xy=(row["canc_delta"], row["dly_delta"]),
                    xytext=(12, 8), textcoords="offset points",
                    color=color, fontsize=12, fontweight="bold", zorder=6)

    ax.set_xlim(-5, 75)
    ax.set_ylim(-15, 32)
    ax.set_xlabel("Cancellation rate change (percentage points)",
                  color=ON_SURFACE_MUTED, fontsize=13)
    ax.set_ylabel("Significant delay rate change (percentage points)",
                  color=ON_SURFACE_MUTED, fontsize=13)

    # Legend
    legend_ax = fig.add_axes([0.06, 0.83, 0.30, 0.10], frameon=False)
    legend_ax.set_xticks([]); legend_ax.set_yticks([])
    legend_ax.set_xlim(0, 1); legend_ax.set_ylim(0, 1)
    legend_rows = [
        ("#1 GNV — Gainesville", DATA_WIND),
        ("#2 SYR — Syracuse",    DATA_PRECIP),
        ("#3 SAV — Savannah",    DATA_HUMIDITY),
        ("Other qualifying airports", ON_SURFACE_FAINT),
        ("bubble size ∝ baseline flight volume", None),
    ]
    for i, (label, color) in enumerate(legend_rows):
        y = 0.92 - i * 0.18
        if color is not None:
            legend_ax.scatter(0.04, y, s=110, facecolor=color,
                              edgecolor=ON_SURFACE_VARIANT, linewidth=0.5)
        legend_ax.text(0.10, y, label, color=ON_SURFACE, fontsize=11, va="center")

    title_block(fig,
                "Hurricane Ian ripple effect: 49 non-FL airports lost ≥20 pp of their FL-bound flights",
                "Non-FL origin airports with FL connectivity · Sept 25–30 vs Sept 1–13 2022 · n_base ≥ 20 · top-3 from Mo 1 / Mo 2.")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Mo 3.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


# ============================================================================
# Natali-S-0 — disruption-score heatmap (5 FL hubs × Sept-Oct 2022)
# ============================================================================
# Disruption score == daily cancellation rate (0.0 = no cancellations,
# 1.0 = full ground-stop). Colorbar capped at 0.4 to match the original
# visual emphasis; values above 0.4 read as the darkest red.
HUB_DAILY_CSV = """d,origin,n,canc,rate
2022-09-01,FLL,203,0,0.0000
2022-09-02,FLL,203,0,0.0000
2022-09-03,FLL,198,1,0.0051
2022-09-04,FLL,196,0,0.0000
2022-09-05,FLL,205,0,0.0000
2022-09-06,FLL,194,1,0.0052
2022-09-07,FLL,180,1,0.0056
2022-09-08,FLL,198,0,0.0000
2022-09-09,FLL,195,0,0.0000
2022-09-10,FLL,185,1,0.0054
2022-09-11,FLL,201,1,0.0050
2022-09-12,FLL,193,0,0.0000
2022-09-13,FLL,181,1,0.0055
2022-09-14,FLL,181,0,0.0000
2022-09-15,FLL,198,0,0.0000
2022-09-16,FLL,195,0,0.0000
2022-09-17,FLL,183,5,0.0273
2022-09-18,FLL,200,8,0.0400
2022-09-19,FLL,191,2,0.0105
2022-09-20,FLL,179,3,0.0168
2022-09-21,FLL,181,0,0.0000
2022-09-22,FLL,196,4,0.0204
2022-09-23,FLL,195,1,0.0051
2022-09-24,FLL,183,0,0.0000
2022-09-25,FLL,201,2,0.0100
2022-09-26,FLL,193,0,0.0000
2022-09-27,FLL,180,2,0.0111
2022-09-28,FLL,182,76,0.4176
2022-09-29,FLL,199,30,0.1508
2022-09-30,FLL,198,15,0.0758
2022-10-01,FLL,188,15,0.0798
2022-10-02,FLL,204,7,0.0343
2022-10-03,FLL,195,0,0.0000
2022-10-04,FLL,184,0,0.0000
2022-10-05,FLL,183,0,0.0000
2022-10-06,FLL,214,0,0.0000
2022-10-07,FLL,211,1,0.0047
2022-10-08,FLL,199,0,0.0000
2022-10-09,FLL,218,0,0.0000
2022-10-10,FLL,206,0,0.0000
2022-10-11,FLL,191,0,0.0000
2022-10-12,FLL,193,0,0.0000
2022-10-13,FLL,217,2,0.0092
2022-10-14,FLL,211,0,0.0000
2022-10-15,FLL,199,0,0.0000
2022-10-16,FLL,218,1,0.0046
2022-10-17,FLL,206,0,0.0000
2022-10-18,FLL,190,0,0.0000
2022-10-19,FLL,193,0,0.0000
2022-10-20,FLL,217,0,0.0000
2022-10-21,FLL,209,0,0.0000
2022-10-22,FLL,199,0,0.0000
2022-10-23,FLL,218,1,0.0046
2022-10-24,FLL,205,0,0.0000
2022-10-25,FLL,187,3,0.0160
2022-10-26,FLL,191,1,0.0052
2022-10-27,FLL,217,0,0.0000
2022-10-28,FLL,210,3,0.0143
2022-10-29,FLL,195,0,0.0000
2022-10-30,FLL,229,0,0.0000
2022-10-31,FLL,202,0,0.0000
2022-09-01,JAX,79,0,0.0000
2022-09-02,JAX,78,0,0.0000
2022-09-03,JAX,68,0,0.0000
2022-09-04,JAX,68,1,0.0147
2022-09-05,JAX,79,0,0.0000
2022-09-06,JAX,76,0,0.0000
2022-09-07,JAX,71,0,0.0000
2022-09-08,JAX,78,1,0.0128
2022-09-09,JAX,75,0,0.0000
2022-09-10,JAX,64,0,0.0000
2022-09-11,JAX,82,0,0.0000
2022-09-12,JAX,79,0,0.0000
2022-09-13,JAX,73,0,0.0000
2022-09-14,JAX,71,1,0.0141
2022-09-15,JAX,80,0,0.0000
2022-09-16,JAX,78,0,0.0000
2022-09-17,JAX,65,0,0.0000
2022-09-18,JAX,82,1,0.0122
2022-09-19,JAX,78,0,0.0000
2022-09-20,JAX,72,0,0.0000
2022-09-21,JAX,70,0,0.0000
2022-09-22,JAX,80,0,0.0000
2022-09-23,JAX,78,1,0.0128
2022-09-24,JAX,65,0,0.0000
2022-09-25,JAX,82,1,0.0122
2022-09-26,JAX,79,0,0.0000
2022-09-27,JAX,73,0,0.0000
2022-09-28,JAX,71,10,0.1408
2022-09-29,JAX,81,81,1.0000
2022-09-30,JAX,77,59,0.7662
2022-10-01,JAX,64,7,0.1094
2022-10-02,JAX,81,0,0.0000
2022-10-03,JAX,77,0,0.0000
2022-10-04,JAX,69,0,0.0000
2022-10-05,JAX,67,0,0.0000
2022-10-06,JAX,79,0,0.0000
2022-10-07,JAX,78,0,0.0000
2022-10-08,JAX,65,0,0.0000
2022-10-09,JAX,81,1,0.0123
2022-10-10,JAX,77,0,0.0000
2022-10-11,JAX,71,0,0.0000
2022-10-12,JAX,68,1,0.0147
2022-10-13,JAX,79,0,0.0000
2022-10-14,JAX,78,0,0.0000
2022-10-15,JAX,66,0,0.0000
2022-10-16,JAX,81,0,0.0000
2022-10-17,JAX,77,0,0.0000
2022-10-18,JAX,71,0,0.0000
2022-10-19,JAX,68,0,0.0000
2022-10-20,JAX,79,0,0.0000
2022-10-21,JAX,78,0,0.0000
2022-10-22,JAX,66,0,0.0000
2022-10-23,JAX,81,0,0.0000
2022-10-24,JAX,78,0,0.0000
2022-10-25,JAX,71,5,0.0704
2022-10-26,JAX,68,1,0.0147
2022-10-27,JAX,79,0,0.0000
2022-10-28,JAX,78,2,0.0256
2022-10-29,JAX,62,0,0.0000
2022-10-30,JAX,81,0,0.0000
2022-10-31,JAX,69,0,0.0000
2022-09-01,MCO,383,3,0.0078
2022-09-02,MCO,387,2,0.0052
2022-09-03,MCO,419,2,0.0048
2022-09-04,MCO,362,0,0.0000
2022-09-05,MCO,383,0,0.0000
2022-09-06,MCO,364,4,0.0110
2022-09-07,MCO,352,5,0.0142
2022-09-08,MCO,370,3,0.0081
2022-09-09,MCO,371,5,0.0135
2022-09-10,MCO,404,1,0.0025
2022-09-11,MCO,399,0,0.0000
2022-09-12,MCO,371,1,0.0027
2022-09-13,MCO,348,1,0.0029
2022-09-14,MCO,351,2,0.0057
2022-09-15,MCO,372,2,0.0054
2022-09-16,MCO,370,0,0.0000
2022-09-17,MCO,399,13,0.0326
2022-09-18,MCO,395,22,0.0557
2022-09-19,MCO,365,11,0.0301
2022-09-20,MCO,348,2,0.0057
2022-09-21,MCO,349,1,0.0029
2022-09-22,MCO,373,3,0.0080
2022-09-23,MCO,370,2,0.0054
2022-09-24,MCO,402,2,0.0050
2022-09-25,MCO,397,3,0.0076
2022-09-26,MCO,372,2,0.0054
2022-09-27,MCO,357,3,0.0084
2022-09-28,MCO,357,287,0.8039
2022-09-29,MCO,381,381,1.0000
2022-09-30,MCO,378,258,0.6825
2022-10-01,MCO,411,31,0.0754
2022-10-02,MCO,403,10,0.0248
2022-10-03,MCO,378,4,0.0106
2022-10-04,MCO,363,2,0.0055
2022-10-05,MCO,359,1,0.0028
2022-10-06,MCO,391,3,0.0077
2022-10-07,MCO,392,3,0.0077
2022-10-08,MCO,419,2,0.0048
2022-10-09,MCO,415,1,0.0024
2022-10-10,MCO,389,1,0.0026
2022-10-11,MCO,380,1,0.0026
2022-10-12,MCO,379,1,0.0026
2022-10-13,MCO,396,2,0.0051
2022-10-14,MCO,393,3,0.0076
2022-10-15,MCO,419,2,0.0048
2022-10-16,MCO,418,2,0.0048
2022-10-17,MCO,393,1,0.0025
2022-10-18,MCO,383,0,0.0000
2022-10-19,MCO,384,0,0.0000
2022-10-20,MCO,400,0,0.0000
2022-10-21,MCO,398,5,0.0126
2022-10-22,MCO,425,0,0.0000
2022-10-23,MCO,421,1,0.0024
2022-10-24,MCO,395,1,0.0025
2022-10-25,MCO,386,2,0.0052
2022-10-26,MCO,385,0,0.0000
2022-10-27,MCO,402,0,0.0000
2022-10-28,MCO,397,3,0.0076
2022-10-29,MCO,424,1,0.0024
2022-10-30,MCO,420,1,0.0024
2022-10-31,MCO,387,1,0.0026
2022-09-01,MIA,265,2,0.0075
2022-09-02,MIA,266,0,0.0000
2022-09-03,MIA,265,1,0.0038
2022-09-04,MIA,260,3,0.0115
2022-09-05,MIA,264,1,0.0038
2022-09-06,MIA,262,0,0.0000
2022-09-07,MIA,255,1,0.0039
2022-09-08,MIA,265,0,0.0000
2022-09-09,MIA,265,2,0.0075
2022-09-10,MIA,258,0,0.0000
2022-09-11,MIA,265,0,0.0000
2022-09-12,MIA,262,1,0.0038
2022-09-13,MIA,253,2,0.0079
2022-09-14,MIA,256,9,0.0352
2022-09-15,MIA,264,0,0.0000
2022-09-16,MIA,265,0,0.0000
2022-09-17,MIA,256,7,0.0273
2022-09-18,MIA,259,11,0.0425
2022-09-19,MIA,262,2,0.0076
2022-09-20,MIA,252,1,0.0040
2022-09-21,MIA,253,0,0.0000
2022-09-22,MIA,262,0,0.0000
2022-09-23,MIA,263,1,0.0038
2022-09-24,MIA,255,2,0.0078
2022-09-25,MIA,259,0,0.0000
2022-09-26,MIA,261,0,0.0000
2022-09-27,MIA,253,21,0.0830
2022-09-28,MIA,258,158,0.6124
2022-09-29,MIA,264,31,0.1174
2022-09-30,MIA,266,20,0.0752
2022-10-01,MIA,261,9,0.0345
2022-10-02,MIA,261,7,0.0268
2022-10-03,MIA,262,4,0.0153
2022-10-04,MIA,254,0,0.0000
2022-10-05,MIA,258,0,0.0000
2022-10-06,MIA,265,0,0.0000
2022-10-07,MIA,266,0,0.0000
2022-10-08,MIA,259,0,0.0000
2022-10-09,MIA,261,3,0.0115
2022-10-10,MIA,264,0,0.0000
2022-10-11,MIA,260,0,0.0000
2022-10-12,MIA,255,0,0.0000
2022-10-13,MIA,265,15,0.0566
2022-10-14,MIA,265,1,0.0038
2022-10-15,MIA,258,0,0.0000
2022-10-16,MIA,262,3,0.0115
2022-10-17,MIA,265,0,0.0000
2022-10-18,MIA,260,0,0.0000
2022-10-19,MIA,255,0,0.0000
2022-10-20,MIA,264,0,0.0000
2022-10-21,MIA,264,0,0.0000
2022-10-22,MIA,260,1,0.0038
2022-10-23,MIA,262,0,0.0000
2022-10-24,MIA,264,2,0.0076
2022-10-25,MIA,260,1,0.0038
2022-10-26,MIA,255,1,0.0039
2022-10-27,MIA,265,0,0.0000
2022-10-28,MIA,265,4,0.0151
2022-10-29,MIA,255,0,0.0000
2022-10-30,MIA,262,0,0.0000
2022-10-31,MIA,261,1,0.0038
2022-09-01,TPA,179,3,0.0168
2022-09-02,TPA,180,0,0.0000
2022-09-03,TPA,194,1,0.0052
2022-09-04,TPA,163,0,0.0000
2022-09-05,TPA,176,0,0.0000
2022-09-06,TPA,172,0,0.0000
2022-09-07,TPA,168,2,0.0119
2022-09-08,TPA,180,1,0.0056
2022-09-09,TPA,182,3,0.0165
2022-09-10,TPA,179,1,0.0056
2022-09-11,TPA,182,1,0.0055
2022-09-12,TPA,181,0,0.0000
2022-09-13,TPA,168,1,0.0060
2022-09-14,TPA,171,2,0.0117
2022-09-15,TPA,180,1,0.0056
2022-09-16,TPA,179,1,0.0056
2022-09-17,TPA,176,2,0.0114
2022-09-18,TPA,181,3,0.0166
2022-09-19,TPA,177,1,0.0056
2022-09-20,TPA,166,1,0.0060
2022-09-21,TPA,168,0,0.0000
2022-09-22,TPA,177,0,0.0000
2022-09-23,TPA,182,1,0.0055
2022-09-24,TPA,176,0,0.0000
2022-09-25,TPA,180,0,0.0000
2022-09-26,TPA,181,1,0.0055
2022-09-27,TPA,169,47,0.2781
2022-09-28,TPA,172,172,1.0000
2022-09-29,TPA,181,181,1.0000
2022-09-30,TPA,185,99,0.5351
2022-10-01,TPA,182,9,0.0495
2022-10-02,TPA,185,6,0.0324
2022-10-03,TPA,184,0,0.0000
2022-10-04,TPA,169,0,0.0000
2022-10-05,TPA,171,0,0.0000
2022-10-06,TPA,181,0,0.0000
2022-10-07,TPA,187,0,0.0000
2022-10-08,TPA,183,0,0.0000
2022-10-09,TPA,188,0,0.0000
2022-10-10,TPA,185,0,0.0000
2022-10-11,TPA,178,0,0.0000
2022-10-12,TPA,178,0,0.0000
2022-10-13,TPA,183,0,0.0000
2022-10-14,TPA,187,0,0.0000
2022-10-15,TPA,182,0,0.0000
2022-10-16,TPA,186,0,0.0000
2022-10-17,TPA,185,0,0.0000
2022-10-18,TPA,177,1,0.0056
2022-10-19,TPA,177,0,0.0000
2022-10-20,TPA,182,0,0.0000
2022-10-21,TPA,186,0,0.0000
2022-10-22,TPA,183,0,0.0000
2022-10-23,TPA,186,0,0.0000
2022-10-24,TPA,184,0,0.0000
2022-10-25,TPA,177,6,0.0339
2022-10-26,TPA,178,1,0.0056
2022-10-27,TPA,181,0,0.0000
2022-10-28,TPA,185,1,0.0054
2022-10-29,TPA,181,0,0.0000
2022-10-30,TPA,186,1,0.0054
2022-10-31,TPA,183,1,0.0055
"""
hub_daily = pd.read_csv(io.StringIO(HUB_DAILY_CSV))
hub_daily["d"] = pd.to_datetime(hub_daily["d"])

# Airport name lookup
AIRPORT_NAMES = {
    "TPA": "Tampa International",
    "MCO": "Orlando International",
    "JAX": "Jacksonville International",
    "FLL": "Fort Lauderdale-Hollywood International",
    "MIA": "Miami International",
}
HEATMAP_ORDER = ["TPA", "MCO", "JAX", "FLL", "MIA"]  # matches original ordering


def render_natali_s0():
    pivot = hub_daily.pivot(index="origin", columns="d", values="rate")
    pivot = pivot.reindex(HEATMAP_ORDER)

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.18, right=0.90, top=0.74, bottom=0.16)
    ax = fig.add_subplot(111)

    # White → pink colormap built from CI data-1 (pink). Cap at 0.4 to match
    # the original colorbar emphasis; values above 0.4 saturate to deepest pink.
    cmap = LinearSegmentedColormap.from_list(
        "ci_white_pink", [SURFACE, "#3a2233", DATA_WIND], N=256)

    # Use pcolormesh so each cell is a full rectangle with proper centering.
    dates = pivot.columns
    rates = pivot.values
    x_edges = np.concatenate([
        [mdates.date2num(dates[0]) - 0.5],
        mdates.date2num(dates) + 0.5,
    ])
    y_edges = np.arange(len(pivot) + 1) - 0.5
    im = ax.pcolormesh(x_edges, y_edges, rates, cmap=cmap, vmin=0, vmax=0.4,
                       shading="flat")
    ax.set_ylim(len(pivot) - 0.5, -0.5)   # top-down ordering

    # axes labelling
    ax.set_yticks(np.arange(len(pivot)))
    ax.set_yticklabels([AIRPORT_NAMES[k] for k in pivot.index],
                       color=ON_SURFACE, fontsize=13)
    ax.xaxis_date()
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=7))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.tick_params(axis="x", colors=ON_SURFACE_VARIANT, labelsize=11, rotation=0)
    ax.tick_params(axis="y", colors=ON_SURFACE, labelsize=12)
    ax.set_xlabel("Date", color=ON_SURFACE_MUTED, fontsize=12)

    # Hurricane window markers (dotted edges, dashed landfall in muted on-surface
    # so the line stays readable over the pink cells).
    ax.axvline(mdates.date2num(TREATMENT_START), color=ON_SURFACE_MUTED,
               linewidth=1.0, linestyle=":", alpha=0.75)
    ax.axvline(mdates.date2num(LANDFALL), color=ON_SURFACE, linewidth=1.4,
               linestyle="--", alpha=0.9)
    ax.axvline(mdates.date2num(pd.Timestamp("2022-10-02")), color=ON_SURFACE_MUTED,
               linewidth=1.0, linestyle=":", alpha=0.75)

    # Landfall label above the heatmap rather than across them
    ax.annotate("Landfall Sep 28", xy=(mdates.date2num(LANDFALL), -0.5),
                xytext=(0, 14), textcoords="offset points",
                ha="center", va="bottom",
                color=ON_SURFACE, fontsize=11, fontweight="bold")

    # colorbar (CI tonal frame)
    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cbar.set_label("Daily cancellation rate (0 = none, 1 = full ground-stop) — colorbar capped at 0.4",
                   color=ON_SURFACE_MUTED, fontsize=11)
    cbar.ax.tick_params(colors=ON_SURFACE_VARIANT)
    cbar.outline.set_edgecolor(SURFACE_GRID)

    title_block(fig,
                "Airport disruption score — Hurricane Ian impact (5 Florida hubs)",
                "Cell = daily cancellation rate per origin airport. TPA / MCO / JAX collapsed Sep 28–30; FLL / MIA cancelled the landfall day, then recovered.")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Natali-S-0.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


# ============================================================================
# Natali-S-2 — recovery panels per FL hub
# ============================================================================
# Period definitions (per panel):
#   Control:  Sept 1–13   (color = data-3 green)
#   Hurricane: Sept 25–30 (color = data-1 pink)
#   Recovery: Oct 1 → first day of 3 consecutive days ≤ recovery_threshold
#             (color = data-2 yellow)
#   Recovery threshold: max(baseline_mean * 3, 0.01) — i.e. operations are
#             considered "normal" once daily cancel rate drops to ≤ 3× control
#             baseline (or ≤ 1% absolute, whichever is higher). Documented in
#             prose so future audits can swap definitions.
RECOVERY_PANEL_ORDER = ["TPA", "MCO", "JAX", "FLL", "MIA"]


def compute_recovery_point(daily: pd.DataFrame, baseline_mean: float) -> pd.Timestamp:
    """Return first day after TREATMENT_END with 3 consecutive days ≤ threshold."""
    threshold = max(baseline_mean * 3, 0.01)
    post = daily[daily["d"] > TREATMENT_END].sort_values("d").reset_index(drop=True)
    for i in range(len(post) - 2):
        window = post.iloc[i:i+3]
        if (window["rate"] <= threshold).all():
            return window.iloc[0]["d"]
    return post.iloc[-1]["d"]  # fallback: last day


def render_natali_s2():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.07, hspace=0.55)

    gs = fig.add_gridspec(5, 1)
    axes = [fig.add_subplot(gs[i]) for i in range(5)]

    for i, (ax, code) in enumerate(zip(axes, RECOVERY_PANEL_ORDER)):
        sub = hub_daily[hub_daily["origin"] == code].sort_values("d").reset_index(drop=True)
        baseline_mean = sub[(sub["d"] >= CONTROL_START) & (sub["d"] <= CONTROL_END)]["rate"].mean()
        recovery_point = compute_recovery_point(sub, baseline_mean)

        # shaded regions
        ax.axvspan(CONTROL_START, CONTROL_END, color=DATA_HUMIDITY, alpha=0.18, zorder=0,
                   label=f"Control Sep 01–13 (μ={baseline_mean*100:.2f}%)")
        ax.axvspan(TREATMENT_START, TREATMENT_END, color=DATA_WIND, alpha=0.18, zorder=0,
                   label="Hurricane Sep 25–30")
        ax.axvspan(TREATMENT_END, recovery_point, color=DATA_PRECIP, alpha=0.18, zorder=0,
                   label=f"Recovery → {recovery_point.strftime('%b %d')}")

        # cancellation rate line + fill
        ax.plot(sub["d"], sub["rate"], color=DATA_DEW, linewidth=1.8, zorder=3)
        ax.fill_between(sub["d"], 0, sub["rate"], color=DATA_DEW, alpha=0.20, zorder=2)

        # recovery point vertical dashed line
        ax.axvline(recovery_point, color=DATA_DEW, linewidth=1.5, linestyle="--", alpha=0.9,
                   zorder=4, label=f"Recovery {recovery_point.strftime('%b %d')}")

        ax.set_ylim(0, 1.05)
        ax.set_xlim(pd.Timestamp("2022-09-01"), pd.Timestamp("2022-10-31"))
        ax.grid(axis="y", color=SURFACE_GRID, linewidth=1.0)
        # Airport code + short city as a 2-line ylabel (fits in left margin)
        short_city = {"TPA": "Tampa", "MCO": "Orlando", "JAX": "Jville",
                      "FLL": "Ft. Laud.", "MIA": "Miami"}[code]
        ax.set_ylabel(f"{code}\n{short_city}",
                      color=ON_SURFACE, fontsize=11, fontweight="bold",
                      rotation=0, ha="right", va="center", labelpad=14)
        ax.tick_params(axis="x", colors=ON_SURFACE_VARIANT, labelsize=9)
        ax.tick_params(axis="y", colors=ON_SURFACE_VARIANT, labelsize=9)
        ax.set_yticks([0, 0.5, 1.0])
        ax.set_yticklabels(["0%", "50%", "100%"])

        # Legend only on the first panel (shared semantics); others suppress to save space.
        if i == 0:
            leg = ax.legend(loc="upper right", fontsize=9, frameon=True, ncol=2,
                            facecolor=SURFACE_CALLOUT, edgecolor=SURFACE_GRID,
                            labelcolor=ON_SURFACE)
            for text in leg.get_texts():
                text.set_color(ON_SURFACE)
        else:
            # show only the recovery date as inline annotation
            ax.annotate(f"recovery {recovery_point.strftime('%b %d')}",
                        xy=(recovery_point, 0.5), xycoords=("data", "axes fraction"),
                        xytext=(6, 0), textcoords="offset points",
                        color=DATA_DEW, fontsize=9, fontweight="bold",
                        va="center")

    for ax in axes[:-1]:
        ax.set_xticklabels([])
    axes[-1].xaxis.set_major_locator(mdates.DayLocator(interval=4))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))

    title_block(fig,
                "Airport recovery — dashed line = first day of 3 consecutive days back to normal",
                "Daily cancellation rate per FL hub. Normal = ≤ 3× control-period mean (or ≤ 1% absolute, whichever higher). Source: BTS On-Time Reporting.")

    add_brand_mark(fig)
    out = os.path.join(OUTDIR, "Natali-S-2.png")
    fig.savefig(out, dpi=100, facecolor=SURFACE)
    plt.close(fig)
    print(f"  ✓ wrote {out}")


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    render_mo3()
    render_natali_s0()
    render_natali_s2()
    print("done.")
