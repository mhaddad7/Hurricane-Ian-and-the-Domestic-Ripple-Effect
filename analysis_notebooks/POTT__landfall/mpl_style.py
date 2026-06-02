"""Apply the Project Below Zero CI (design/design.md) to matplotlib.

Usage:

    from design.mpl_style import load_tokens, apply_ci, resolve

    tokens = load_tokens()
    c = apply_ci(tokens)                    # also sets global rcParams
    ax.bar(x, y, color=c["data-1"])         # raw token
    ax.plot(x, y, color=resolve(tokens, "{colors.positive}"))  # ref form

Token references like `"{colors.primary}"` are resolved recursively.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

DESIGN_MD = Path(__file__).resolve().parent / "design.md"

# Fixed mapping from variable name → data slot, per design.md prose section "Colors".
DATA_PALETTE_KEYS = ["data-1", "data-2", "data-3", "data-4", "data-5", "data-6"]
DATA_VARIABLE_KEYS = [
    "data-wind", "data-precipitation", "data-humidity",
    "data-dew-point", "data-temperature", "data-air-pressure",
]

_REF_RE = re.compile(r"^\{([\w\-]+(?:\.[\w\-]+)+)\}$")


def load_tokens(path: Path | str | None = None) -> dict[str, Any]:
    """Parse YAML frontmatter from design.md."""
    p = Path(path) if path else DESIGN_MD
    text = p.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.DOTALL)
    if not m:
        raise ValueError(f"No YAML frontmatter in {p}")
    return yaml.safe_load(m.group(1))


def resolve(tokens: dict, value: Any, _seen: tuple[str, ...] = ()) -> Any:
    """Resolve a `{path.to.token}` reference; pass-through for literals."""
    if not isinstance(value, str):
        return value
    m = _REF_RE.match(value.strip())
    if not m:
        return value
    path = m.group(1)
    if path in _seen:
        raise ValueError(f"Cyclic token reference: {' -> '.join(_seen + (path,))}")
    cur: Any = tokens
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            raise KeyError(f"Unresolved token reference: {{{path}}}")
        cur = cur[key]
    return resolve(tokens, cur, _seen + (path,))


def colors(tokens: dict) -> dict[str, str]:
    """Return a flat dict of all color tokens with references resolved."""
    raw = tokens.get("colors", {})
    return {k: resolve(tokens, v) for k, v in raw.items()}


def apply_ci(tokens: dict) -> dict[str, str]:
    """Push CI tokens into matplotlib rcParams. Returns resolved color dict."""
    # Local import keeps the module importable without matplotlib (for token-only consumers).
    import matplotlib.pyplot as plt

    c = colors(tokens)
    plt.rcParams.update({
        # surfaces
        "figure.facecolor": c["surface"],
        "axes.facecolor": c["surface"],
        "savefig.facecolor": c["surface"],
        # axes spines and labels
        "axes.edgecolor": c["on-surface-muted"],
        "axes.labelcolor": c["on-surface-muted"],
        "axes.titlecolor": c["on-surface"],
        # ticks
        "xtick.color": c["on-surface-variant"],
        "ytick.color": c["on-surface-variant"],
        # grid: surface-grid is the tonal layer one step above surface
        "grid.color": c["surface-grid"],
        "grid.linewidth": 1.0,
        "axes.grid": False,                   # per-plot opt-in
        "axes.axisbelow": True,               # grid stays below data marks
        # text
        "text.color": c["on-surface"],
        # spines: design.md says spines off; tonal grid does the structure
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        # typography: Inter is the design.md target; fall back to DejaVu Sans locally
        "font.family": "DejaVu Sans",
        "font.size": 14,
        # output: 1920x1080 at dpi=100
        "savefig.dpi": 100,
        "figure.dpi": 100,
    })
    return c


# --- helpers --------------------------------------------------------------
def variable_palette(tokens: dict) -> dict[str, str]:
    """Resolve the six per-variable color aliases to concrete hex strings."""
    c = colors(tokens)
    return {k: c[k] for k in DATA_VARIABLE_KEYS}


def slot_palette(tokens: dict) -> list[str]:
    """Resolve data-1..data-6 in order."""
    c = colors(tokens)
    return [c[k] for k in DATA_PALETTE_KEYS]
