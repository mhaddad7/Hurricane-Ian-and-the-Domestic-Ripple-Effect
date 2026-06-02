---
version: alpha
name: "Project Below Zero — Data-Slide CI"
description: "Dark-mode, editorial data-visualization identity for PowerPoint slides (1920×1080, 16:9). Pinned to canvas.png as the visual anchor."
colors:
  surface: "#0F1B23"
  surface-grid: "#1B2730"
  surface-callout: "#3A444D"
  on-surface: "#FFFFFF"
  on-surface-muted: "#9DA1A4"
  on-surface-variant: "#81868A"
  on-surface-faint: "#5A5F62"
  primary: "#FFFFFF"
  data-1: "#EA6894"
  data-2: "#F4D348"
  data-3: "#57BE6F"
  data-4: "#71BFE5"
  data-5: "#A576D4"
  data-6: "#2EE7EA"
  data-wind: "{colors.data-1}"
  data-precipitation: "{colors.data-2}"
  data-humidity: "{colors.data-3}"
  data-dew-point: "{colors.data-4}"
  data-temperature: "{colors.data-5}"
  data-air-pressure: "{colors.data-6}"
  positive: "{colors.data-1}"
  negative: "{colors.data-6}"
typography:
  headline-display:
    fontFamily: Inter
    fontSize: 28px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: 0.08em
  chart-title:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: 0.04em
  axis-label:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: 0.02em
  axis-tick:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: 400
    lineHeight: 1
    letterSpacing: 0.02em
  annotation:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: 0.02em
  annotation-emphasis:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: 0.04em
  value-label:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: 600
    lineHeight: 1
    letterSpacing: 0em
  legend-label:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: 0.02em
  summary-caption:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: 0.08em
rounded:
  none: 0px
  sm: 2px
  md: 4px
  lg: 8px
  full: 9999px
spacing:
  unit: 8px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  safe-margin: 64px
  gutter: 32px
  header-height: 96px
  slide-width: 1920px
  slide-height: 1080px
  bar-gap: 8px
  group-gap: 24px
  grid-stroke: 1px
  axis-stroke: 1px
  callout-padding: 16px
  callout-leader: 1px
components:
  slide-canvas:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.chart-title}"
    padding: "{spacing.safe-margin}"
    width: "{spacing.slide-width}"
    height: "{spacing.slide-height}"
  chart-title-bar:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.headline-display}"
    height: "{spacing.header-height}"
    padding: "{spacing.lg}"
  bar-horizontal:
    backgroundColor: "{colors.data-1}"
    rounded: "{rounded.sm}"
    height: 28px
    padding: "{spacing.xs}"
  bar-horizontal-secondary:
    backgroundColor: "{colors.data-6}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-vertical:
    backgroundColor: "{colors.data-1}"
    rounded: "{rounded.sm}"
    width: 28px
  bar-wind:
    backgroundColor: "{colors.data-1}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-precipitation:
    backgroundColor: "{colors.data-2}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-humidity:
    backgroundColor: "{colors.data-3}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-dew-point:
    backgroundColor: "{colors.data-4}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-temperature:
    backgroundColor: "{colors.data-5}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-air-pressure:
    backgroundColor: "{colors.data-6}"
    rounded: "{rounded.sm}"
    height: 28px
  legend-swatch-wind:
    backgroundColor: "{colors.data-wind}"
    rounded: "{rounded.sm}"
    size: 12px
  legend-swatch-precipitation:
    backgroundColor: "{colors.data-precipitation}"
    rounded: "{rounded.sm}"
    size: 12px
  legend-swatch-humidity:
    backgroundColor: "{colors.data-humidity}"
    rounded: "{rounded.sm}"
    size: 12px
  legend-swatch-dew-point:
    backgroundColor: "{colors.data-dew-point}"
    rounded: "{rounded.sm}"
    size: 12px
  legend-swatch-temperature:
    backgroundColor: "{colors.data-temperature}"
    rounded: "{rounded.sm}"
    size: 12px
  legend-swatch-air-pressure:
    backgroundColor: "{colors.data-air-pressure}"
    rounded: "{rounded.sm}"
    size: 12px
  bar-positive:
    backgroundColor: "{colors.positive}"
    rounded: "{rounded.sm}"
    height: 28px
  bar-negative:
    backgroundColor: "{colors.negative}"
    rounded: "{rounded.sm}"
    height: 28px
  axis-label:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface-muted}"
    typography: "{typography.axis-label}"
    padding: "{spacing.xs}"
  axis-tick:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface-variant}"
    typography: "{typography.axis-tick}"
    padding: "{spacing.xs}"
    height: 8px
  grid-line:
    backgroundColor: "{colors.surface-grid}"
    height: 1px
  annotation-callout:
    backgroundColor: "{colors.surface-callout}"
    textColor: "{colors.on-surface}"
    typography: "{typography.annotation}"
    rounded: "{rounded.sm}"
    padding: "{spacing.sm}"
  annotation-emphasis:
    backgroundColor: "{colors.surface-callout}"
    textColor: "{colors.on-surface}"
    typography: "{typography.annotation-emphasis}"
    rounded: "{rounded.sm}"
    padding: "{spacing.sm}"
  summary-card:
    backgroundColor: "{colors.surface-callout}"
    textColor: "{colors.on-surface}"
    typography: "{typography.summary-caption}"
    rounded: "{rounded.md}"
    padding: "{spacing.callout-padding}"
    width: 360px
  legend-key-row:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.legend-label}"
    padding: "{spacing.xs}"
    height: 20px
  legend-swatch:
    backgroundColor: "{colors.data-1}"
    rounded: "{rounded.sm}"
    size: 12px
  mini-chart-inset:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface-muted}"
    typography: "{typography.summary-caption}"
    rounded: "{rounded.md}"
    padding: "{spacing.md}"
    width: 380px
    height: 200px
  value-label:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.value-label}"
    padding: "{spacing.xs}"
  brand-mark:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface-faint}"
    size: 24px
    padding: "{spacing.sm}"
---

# Project Below Zero — Data-Slide CI

## Overview

Project Below Zero is a research presentation on how cold-weather and meteorological variables correlate with flight cancellations. The design system exists to render every slide in one identity so that mixed-author decks read as a single editorial document.

The visual language is "Editorial Dark Telemetry": deep navy surface, six high-saturation data hues, generous negative space, no decorative chrome. Every slide is a chart-first composition — title across the top, primary chart left of center, supporting metadata (mini chart, legend, summary callout) right of center. Annotations sit inside the chart with leader lines, never in margins. The slide is read like a single instrument panel, not a slideshow page.

Tone is research-grade rather than corporate-deck: factual headlines in uppercase, italic-free body, no gradients, no drop shadows, no decorative photography. The brand mark is a small diamond in the bottom-right corner — present, but never a focal point.

## Colors

The palette is anchored in a single near-black navy surface (`#0F1B23`) and six categorical data hues chosen for maximum hue separation on that surface. The six hues are fixed to weather variables; they are never reassigned to other dimensions.

- **Surface (#0F1B23):** The canvas. Every slide background is this color edge-to-edge. There is no white mode.
- **Surface Grid (#1B2730):** Tint used for chart grid lines and axis baselines. Sits one step above surface so the grid is visible without competing with data.
- **Surface Callout (#3A444D):** Slate fill for the summary card, annotation callouts, and the mini-chart inset frame. The only non-data fill above the surface.
- **On-Surface (#FFFFFF):** Pure white for chart titles, value labels, and emphasized annotation text.
- **On-Surface Muted (#9DA1A4):** Cool gray for body annotations, legend labels, and subdued metadata.
- **On-Surface Variant (#81868A):** Lower-contrast gray for axis tick numerals and de-emphasized scale labels.
- **On-Surface Faint (#5A5F62):** Reserved for the brand-mark glyph and inactive states. Never used for primary data labels.

**Data series — fixed assignment, in this order on a six-row chart from top to bottom (positive→negative correlation):**

- **data-1 / data-wind (#EA6894)** — Wind speed. Strongest positive correlation hue.
- **data-2 / data-precipitation (#F4D348)** — Precipitation.
- **data-3 / data-humidity (#57BE6F)** — Humidity.
- **data-4 / data-dew-point (#71BFE5)** — Dew point.
- **data-5 / data-temperature (#A576D4)** — Temperature.
- **data-6 / data-air-pressure (#2EE7EA)** — Air pressure. Strongest negative correlation hue.

The `positive` alias resolves to `data-1` (pink) and `negative` resolves to `data-6` (cyan). Diverging-bar charts (Natalia 3 family) use these two aliases for the signed direction; everything else uses the variable-specific token.

## Typography

A single typeface — **Inter** — carries the whole system. Inter's neutral geometry survives at 11px tick labels and at 28px display, which is the working range of a data slide. No serifs, no display alternates, no second family.

- **Headline-display** (28px / 700 / 0.08em uppercase) — the slide title bar. Always uppercase, generous letter-spacing, single line. Wrapping is forbidden; cut the title rather than wrapping.
- **Chart-title** (16px / 600) — sub-titles for inset charts and the summary card.
- **Axis-label** (13px / 500) — variable names on the y-axis of horizontal bars.
- **Axis-tick** (11px / 400) — numeric scale ticks. Always set in `on-surface-variant`.
- **Annotation** (12px / 500) and **annotation-emphasis** (12px / 700) — leader-line callouts. The emphasis weight is reserved for the *finding* (e.g. "HIGHEST POSITIVE CORRELATION"); the regular weight is for the supporting clause.
- **Value-label** (12px / 600) — numeric values printed at bar ends.
- **Legend-label** (12px / 500) and **summary-caption** (11px / 600 / 0.08em uppercase) — for the legend and the SUMMARY ANALYSIS card title.

No italics. No second weight inside a single text run. Numbers are tabular by default — set `fontFeature: "tnum"` at render time if the renderer supports OpenType features.

## Layout

Every slide is rendered at **1920 × 1080 px (16:9)**. This is the PowerPoint widescreen default and is non-negotiable — Flow output is downstream-consumed in PPTX, so any other canvas size breaks layout.

- **Safe margin:** 64px on every edge. No data, axis, or label crosses this margin. The brand mark sits inside the bottom-right safe area.
- **Header band:** 96px tall, flush to the top safe margin. Contains the headline-display title plus an optional right-aligned secondary label.
- **Primary chart area:** the left ~60% of the content area (≈1080px wide × 800px tall). Always left-aligned to the safe margin.
- **Sidebar column:** the right ~36% (≈640px wide). Stacks vertically: mini-chart inset on top (~200px tall), summary card below (~200px tall), legend at the bottom (~120px tall).
- **Gutter between primary chart and sidebar:** 32px.
- **Bar gap (within a series):** 8px. **Group gap (between groups):** 24px.
- **Grid stroke / axis stroke:** 1px, color `surface-grid`. Never thicker; never doubled.
- **Spacing scale:** 8px base unit with steps 4 / 8 / 16 / 24 / 32 / 64.

Charts are anchored on a single zero axis when data is signed (positive and negative correlations). The zero axis is rendered in `on-surface-muted`, not in `surface-grid`, so it reads as a structural line rather than a grid line.

## Elevation & Depth

The design is flat. Depth is conveyed through **tonal layers**, not shadow:

- **Layer 0** — Slide surface (`#0F1B23`).
- **Layer 1** — Grid lines and axes (`#1B2730`). One tonal step above the surface; structural only.
- **Layer 2** — Data marks (bars, dots, lines). Full-saturation hues from the six-color palette.
- **Layer 3** — Callouts and inset frames (`#3A444D`). Solid fills, no transparency, no blur. The callout sits above data without obscuring it because callouts are positioned in negative space.

No drop shadows. No blurs. No gradients. No glow. Borders are 1px solid `surface-grid` only when a fill alone is insufficient to separate two adjacent fills (which is rare).

## Shapes

The shape language is **rectilinear with a 2px chamfer**. Bars, callout boxes, legend swatches, and the summary card all use `rounded.sm` (2px). The corner is just soft enough to read as intentional but never so soft that the chart starts to look infographic.

- **Bars:** `rounded.sm` (2px) on the cap-end (the end opposite the baseline). The baseline end is square.
- **Callout boxes / summary card:** `rounded.sm` (2px) all four corners.
- **Mini-chart inset:** `rounded.md` (4px) — slightly softer to read as a containerized aside.
- **Legend swatches:** `rounded.sm` (2px), square aspect ratio 12×12.
- **Brand mark:** a 24×24 diamond (rotated square), single 1px stroke in `on-surface-faint`, no fill.
- **Leader lines:** straight 1px segments in `on-surface-muted` ending in a 3px solid dot at the data anchor point. No arrows.

Circular elements are avoided unless the chart type genuinely requires them (e.g., scatterplot points, which use a 4px dot in the variable's data color).

## Components

- **slide-canvas** — the 1920×1080 dark surface with the 64px safe margin already applied. Every render begins here.
- **chart-title-bar** — top-band container for the headline-display title. 96px tall, full content width.
- **bar-horizontal** — the primary mark for correlation-style charts. Default fill is `data-1`; the renderer rewrites the fill per row from the fixed variable→color map.
- **bar-horizontal-secondary** — used only when a horizontal-bar chart needs a second series (rare). Default fill `data-6`.
- **bar-vertical** — the primary mark for time-series and grouped-bar charts (Mo 1, Mo 2, Natalia 2).
- **axis-label** — variable-name labels on the y-axis. Set in `on-surface-muted`.
- **axis-tick** — numeric scale labels on the x-axis. Set in `on-surface-variant`, one weight lighter than `axis-label`.
- **grid-line** — 1px horizontal or vertical line in `surface-grid`. Used sparingly; one grid line per major tick is enough.
- **annotation-callout** — a slate-filled box with leader line and dot. Used for per-data-point callouts ("HIGHEST POSITIVE CORRELATION").
- **annotation-emphasis** — the bold variant of annotation-callout for the finding clause.
- **summary-card** — the "SUMMARY ANALYSIS" panel. Slate fill, white title, bullet list with hue-tagged variable names.
- **legend-key-row** — one row per data series in the legend stack. 12×12 swatch + 8px gap + label.
- **legend-swatch** — the 12×12 colored chip that prefixes a legend row.
- **mini-chart-inset** — the small reference chart in the top of the sidebar (e.g., "HISTORICAL CORRELATION DATA 2018–2021 AVG"). Same chart type as the primary, scaled to fit.
- **value-label** — numeric value printed at the cap-end of a bar. White, 12px / 600.
- **brand-mark** — 24×24 diamond glyph in `on-surface-faint`, anchored to the bottom-right safe corner.

## Do's and Don'ts

**Do:**

- Do render every slide at exactly 1920×1080 px (16:9) with the 64px safe margin enforced.
- Do hold the six data colors to their fixed variable assignments — wind/pink, precipitation/yellow, humidity/green, dew point/light blue, temperature/purple, air pressure/cyan. Reordering breaks cross-slide recognition.
- Do set every chart title in uppercase headline-display with the 0.08em tracking. Title case or sentence case is off-brand.
- Do place annotation callouts inside the chart area with a 1px leader line to a 3px dot at the data anchor.
- Do keep the surface a single solid `#0F1B23` from edge to edge — full-bleed, no margin tint, no vignette.
- Do leave generous negative space around the summary card and mini-chart inset so the slate fills read as deliberate, not crowded.
- Do use the `positive`/`negative` aliases (pink/cyan) on signed correlation bars, and the per-variable token on un-signed series.

**Don't:**

- Do **not** use solid white or light-mode backgrounds — the base surface is always near-black navy `#0F1B23`.
- Do **not** use the six data colors for non-data elements (icons, titles, body text, dividers). They are reserved for data marks and their matched legend swatches.
- Do **not** render slides outside 16:9 1920×1080. Square, 4:3, and vertical formats are not supported by this CI.
- Do **not** use serif typefaces anywhere. Inter is the only family; no second display face, no monospace.
- Do **not** add drop shadows, glows, blurs, or gradients on bars, text, callouts, or the surface itself. The design is intentionally flat.
- Do **not** introduce a 7th data color, even temporarily. If a chart needs a 7th series, re-bucket the data instead of expanding the palette.
- Do **not** wrap or two-line the headline-display title. If the headline doesn't fit on one line at 28px, shorten the title.
- Do **not** italicize anything. Italic emphasis is not part of this system; use `annotation-emphasis` (700 weight) instead.
- Do **not** place annotations in the slide margin with arrows pointing into the chart — annotations live inside the chart area with a leader line out to a dot on the data anchor.
