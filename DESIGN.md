---
name: Returns-spike monitor
description: A daily return-alarm dashboard dressed as airport wayfinding; yellow ground, sign-black bands, a live departure board.
colors:
  wayfinding-yellow: "#FFCC00"
  sign-black: "#111111"
  pictogram-white: "#FFFFFF"
  frame-grey: "#3A3A3A"
  ground-ink-2: "#3A3200"
  band-ink-2: "#E6CF7A"
  panel-ink-2: "#4A4A4A"
  board-amber: "#C9A200"
  board-dim: "#9C8A3A"
  dark-panel: "#1C1C1C"
  dark-panel-ink: "#F2F2F2"
  dark-panel-ink-2: "#BDBDBD"
  mark-2: "#6E6E6E"
  errata-red: "#B00020"
typography:
  display:
    fontFamily: "Frutiger, Segoe UI Variable Display, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Calibri, sans-serif"
    fontSize: "clamp(48px, 7.2vw, 104px)"
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: "-0.025em"
  gate-number:
    fontFamily: "Frutiger, Segoe UI Variable Display, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Calibri, sans-serif"
    fontSize: "clamp(48px, 6vw, 88px)"
    fontWeight: 700
    lineHeight: 0.85
    letterSpacing: "-0.03em"
  sign-number:
    fontFamily: "Frutiger, Segoe UI Variable Display, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Calibri, sans-serif"
    fontSize: "clamp(40px, 4vw, 56px)"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Frutiger, Frutiger Next LT, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Fira Sans, Calibri, sans-serif"
    fontSize: "clamp(22px, 2.6vw, 30px)"
    fontWeight: 700
    lineHeight: 1.1
  sign-title:
    fontFamily: "Frutiger, Frutiger Next LT, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Fira Sans, Calibri, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.2
  figure:
    fontFamily: "Frutiger, Segoe UI Variable Display, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Calibri, sans-serif"
    fontSize: "22px"
    fontWeight: 700
    lineHeight: 1.2
  title:
    fontFamily: "Frutiger, Frutiger Next LT, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Fira Sans, Calibri, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "Frutiger, Frutiger Next LT, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Fira Sans, Calibri, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  lead:
    fontFamily: "Frutiger, Frutiger Next LT, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Fira Sans, Calibri, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.5
  note:
    fontFamily: "Frutiger, Frutiger Next LT, Segoe UI, Seravek, Myriad Pro, Source Sans 3, Noto Sans, Fira Sans, Calibri, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.45
  label-mono:
    fontFamily: "Cascadia Mono, SF Mono, Consolas, Liberation Mono, ui-monospace, monospace"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1
  board:
    fontFamily: "Cascadia Mono, SF Mono, Consolas, Liberation Mono, ui-monospace, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.35
rounded:
  none: "0"
spacing:
  xs: "6px"
  sm: "10px"
  md: "14px"
  lg: "16px"
  gutter: "22px"
  stop-gap: "30px"
components:
  settings-band:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
    padding: "10px 22px"
  section-band:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
    typography: "{typography.headline}"
    padding: "10px 0 10px 14px"
  pictogram-square:
    backgroundColor: "{colors.wayfinding-yellow}"
    textColor: "{colors.sign-black}"
    size: "44px"
    rounded: "{rounded.none}"
  hanging-sign:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
    padding: "14px 0 14px 16px"
  chart-panel:
    backgroundColor: "{colors.pictogram-white}"
    textColor: "{colors.sign-black}"
    padding: "14px 16px"
    rounded: "{rounded.none}"
  departure-board:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
    typography: "{typography.board}"
  corridor-sign:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
    padding: "12px 14px"
  button-outline:
    textColor: "{colors.sign-black}"
    height: "36px"
    padding: "0 12px"
    rounded: "{rounded.none}"
  button-outline-hover:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
  source-chip:
    textColor: "{colors.sign-black}"
    typography: "{typography.label-mono}"
    padding: "4px 6px"
  segmented-pressed:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.wayfinding-yellow}"
    height: "32px"
---

# Design System: Returns-spike monitor

## Overview

**Creative North Star: "The Signed Concourse"**

The page is an airport concourse. The visitor stands on a yellow ground, reads sign-black bands with yellow type, and follows arrows locked to the edges of those bands. The headline count is set at gate-number scale. A black departure board in yellow monospace holds the live alarm queue. Charts sit on white framed panels, like the timetable posters fixed between signs. Every sign carries one message and one pictogram.

The world is wayfinding, so everything is square: square corners, square pictogram plates, solid fills, and borders thick enough to read from across a hall. Depth comes from fill swaps (yellow ground, black band, white panel), never from shadow. Motion is the one mechanical gesture of a split-flap board: rows re-flap when their status changes.

Everything is computed live in the page from embedded data, with no network and no web fonts. Honesty is a visual rule here: live figures, static figures and illustration settings each look different.

**Key Characteristics:**
- Yellow ground (light) / black ground (dark); bands and signs swap to the opposite colour pair.
- Sentence-case humanist sans, monumental only for counts.
- Square everything; 2-3px rules and frames; no radius, no shadow.
- Pictograms are inline SVG symbols on inset squares; arrows sit in their own edge cell.
- Charts are one colour (currentColor); yellow marks only an alarm, the capacity zone or a total.

## Colors

Two-colour signage (yellow and black) with white panels; neutrals exist only to frame and dim.

### Primary
- **Wayfinding Yellow** (wayfinding-yellow): the light-theme page ground, band and sign type, board type, and the single highlight in charts (`--hl`). In dark it becomes the type colour and the band fill.
- **Sign Black** (sign-black): band, sign, board and pressed-control fill in light; the page ground in dark. Also all body type and chart marks in light.

### Neutral
- **Pictogram White** (pictogram-white): chart-panel fill in light; new rows on the board (alarms not in the memo's set).
- **Frame Grey** (frame-grey): the 3px frame around the hanging sign, corridor signs and board in light (yellow in dark).
- **Ground Ink 2** (ground-ink-2): secondary text on yellow (captions, footer, dataset line). It doubles as secondary text on yellow bands in dark.
- **Band Ink 2** (band-ink-2): secondary text on black bands and signs in light; `--fg-2` in dark. Currently hard-coded in several selectors rather than tokenized.
- **Panel Ink 2** (panel-ink-2) / **Dark Panel Ink 2** (dark-panel-ink-2): notes inside chart panels.
- **Dark Panel** (dark-panel) / **Dark Panel Ink** (dark-panel-ink): panel fill and text in dark.
- **Board Amber** (board-amber): board column headers and the empty-state line. **Board Dim** (board-dim): memo alarms the visitor's settings drop.
- **Mark 2** (mark-2): secondary chart marks.

### Error
- **Errata Red** (errata-red): only the errata strip and a failed self-check chip. Never a data colour.

### Named Rules
**The Swap Rule.** Dark mode is not a dimmed light mode; it swaps the pair. Ground goes black with yellow type, bands go yellow with black type (`--band`/`--band-fg`), panels go #1C1C1C, frames go yellow. Any new surface must name its light and dark pair through the tokens, never one fixed hex.

**The One Highlight Rule.** Inside charts, yellow (`--hl`) marks only an alarm, the analyst-capacity zone, or the total bar. Everything else is currentColor at varying weight, dash and opacity.

## Typography

**Display Font:** Frutiger when installed, else Segoe UI Variable Display / Segoe UI / Seravek / Myriad Pro / Source Sans 3 / Noto Sans
**Body Font:** the same humanist stack (Frutiger, Segoe UI, Seravek ... Calibri)
**Label/Mono Font:** Cascadia Mono / SF Mono / Consolas

**Character:** One humanist sans, the signage family, in sentence case. Mono is reserved for machine output: the board, settings summary, source chips and footer. Tabular figures are set on the body, so every number lines up.

### Hierarchy
- **Display** (700, clamp 48-104px, 0.95): the hero answer only ("16 alarms, not 51").
- **Gate number** (700, clamp 48-88px, 0.85, -0.03em): comparative counts in panels; the hanging sign's count uses a smaller step (clamp 40-56px).
- **Headline** (700, clamp 22-30px, 1.1): section band titles.
- **Title** (700, 17px): panel titles. **Sign title** (700, 20px): corridor sign titles, the hanging sign and the hero lede. **Figure** (700, 22px): numbers inside the sign line and the corridor step squares.
- **Body / Lead** (15px / 17px, 1.5, max 68ch): running text, sign descriptions, buttons and controls; the hero lede uses the 20px step, max 56ch.
- **Note** (13px, 1.45, max 86ch): chart captions and caveats.
- **Label mono** (600, 12px): chips, source chips, chart axis text, board headers (uppercase, 0.06em); the board body is 13px.
- **The ramp is closed:** 12, 13, 15, 17, 20 and 22px, plus the display clamps (hero, gate number, the hanging sign's smaller number, band headline). A new size needs a reason and an entry here.

### Named Rules
**The Gate Number Rule.** Monumental size is for counts only. Prose is never set larger than 22px.

**The Machine Voice Rule.** Mono means "computed or quoted by a machine": the board, settings summary, script names and footer. Narrative text is never mono.

## Layout

A two-column shell: a sticky 232px directory rail on the left and the concourse on the right. A sticky settings band sits at the top of the content column; `scroll-padding-top` follows the band's live height (a ResizeObserver, set once before the first jump), so anchors and focus clear it even with Adjust open. Sections ("stops") use a 22px gutter. Section bands bleed to the column edge with negative margins and are separated by 30px above. Panels stack with 16px gaps, and pairs use a two-column grid.

Breakpoints: at 1100px the settings panel goes to 3 columns and the hero to 1 column. At 900px the rail collapses into a horizontal scrolling tab strip, the gutter drops to 14px, pairs stack, corridor signs drop the "when" column under the text, and every control grows to a 40px minimum. At 480px the settings panel is a single column and the summary hides. Tables keep a 540px minimum width inside a horizontal scroller on narrow screens.

## Elevation & Depth

Flat. There are no box-shadows anywhere. Depth is the fill order: ground, then band or sign (inverted pair), then white panel framed by a 2px rule. Sticky elements (rail, settings band, board headers) separate by fill alone.

**The No-Shadow Rule.** Signs are printed, not floating. Separate layers with a fill swap or a 2-3px rule, never a shadow.

## Shapes

No border radius anywhere. Rules are 2px for panels, controls and the directory, 3px for signs and the board, 4px top and bottom on section bands, and 1.5px for source chips. Pictogram plates are squares (38, 44, 56 or 58px) with the pictogram in the inverse colour. Arrow cells are full-height blocks locked to the right edge of a band or sign. In print every filled plate becomes a 2px black outline.

## Components

### Buttons
- **Shape:** square, 2px border in the current ink, 36px high (40px under 900px).
- **Outline (default):** transparent; hover fills with the ink and the text takes the ground colour.
- **Solid:** sign-black with yellow text; hover reverses to outline.
- **Disabled:** `aria-disabled`, 45% opacity.

### Settings band (signature)
Sticky and sign-black (yellow in dark). Always visible: title with dial pictogram, a state badge, the k slider with its mono output, a mono summary, and an "Adjust" toggle that opens a 5-column control panel. The state badge has a solid border at the memo's settings ("Memo's settings") and a dashed border otherwise ("Your settings: an illustration"). A "Back to the memo's settings" footer appears only off-memo. Segmented controls are 2px-framed groups; the pressed segment fills with the band ink.

### Section band and pictogram square
A full-bleed band with a yellow inset pictogram square (44px), an h2 with a one-line subtitle, and a down-arrow cell locked to the right edge. One message per band. The Method band, the last stop, has no arrow.

### Hanging sign
The hero's link to the September section: an inverted panel with a 56px pictogram plate, a bold title, a subtitle in band-ink-2, a gate-scale count, and an arrow cell spanning all rows on the right edge. 3px frame (grey in light, yellow in dark). Hover underlines the title.

### Comparative sign line
A single line between 2px rules: a person pictogram plate, then the live alarm rate set in display bold against the stated capacity and the chance-only count.

### Departure board (signature)
Black board, yellow mono rows, amber uppercase headers, sticky header row, 440px scroll. Status column: Alarm, New (white rows: not in the memo's set), Dropped (dim rows: memo alarms these settings lose; struck through in print). A Review column shows `PR-n` when the alarm belongs to a platform review under the cluster rule. A row re-flaps only when its status changes, never on the first render. Filter buttons in the head use `aria-pressed`.

### Chart panels
White framed panels (2px black; yellow frame on #1C1C1C in dark) holding inline SVG. Every chart has `role="img"`, a caption paragraph it is labelled by, and either a "Show the numbers" disclosure with a full table or an adjacent table. Values with tooltips open on hover for mouse, on tap for touch, and close on Escape or an outside tap.

### Source chips
A small mono tag beside a heading or sentence that names where a static figure comes from. **Solid border** = a committed script reproduces it (`bridge_sep2015.py`, `dq_log`). **Dashed border** = quoted from a memo, the README or the evidence pack and not reproduced here.

### Playbook corridor (signature)
A vertical list of numbered signs: a 58px square with the step number, a bold question with one sentence of action, and a right-aligned "when" cell with the owner below. Closure codes follow as 2px-outlined tags.

### Self-check chip
A mono chip in the rail tools ("Self-check n/n") linking to Method. On failure it turns errata red, and an alert strip appears under the settings band.

## Do's and Don'ts

### Do:
- **Do** give every new section a band with a pictogram square and an edge-locked arrow cell, and give it one message.
- **Do** draw chart marks in currentColor and differentiate with weight, dash (4 3 / 5 3), opacity and shape (filled vs open squares, triangles for alarms); keep yellow for an alarm, the capacity zone or a total.
- **Do** pair every chart with a caption and a table of its values.
- **Do** label any figure the page does not recompute with a source chip: solid if a committed script reproduces it, dashed if it is quoted from a memo or the README.
- **Do** label any non-memo setting as an illustration (the dashed state badge) and offer the way back.
- **Do** set focus rings to 3px in the local ink: `--fg` on the ground, `--band-fg` inside the settings band, #FFCC00 on the board.
- **Do** announce only changes through the polite live region (debounced 400ms, skipped when the text is unchanged).
- **Do** keep motion to the single `steps(3)` clip-path flap (160ms), and leave the reduced-motion override in place.
- **Do** keep print legible: white ground, black outlines in place of filled plates, controls hidden, scroll areas expanded.

### Don't:
- **Don't** round a corner or add a shadow.
- **Don't** colour return % red, or use red for anything but errata and a failed self-check.
- **Don't** use mono for narrative text, or set prose at gate-number scale.
- **Don't** hard-code a single-theme hex on a new surface; route it through the token pair so dark mode swaps it.
- **Don't** flash board rows on first render or on unchanged status.
- **Don't** load a web font or any network resource.
