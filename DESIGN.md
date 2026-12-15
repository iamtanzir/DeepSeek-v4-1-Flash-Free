---
name: Stack Console
description: Local-first console for the DeepSeek V4.1 Flash free stack — glass panels over a moving light field, with probed status and hardware fit.
colors:
  bg: "#0a0618"
  ground-violet: "#2c1068"
  ground-magenta: "#5c0f47"
  ground-teal: "#062f45"
  glass: "rgba(13, 9, 30, 0.68)"
  glass-soft: "rgba(13, 9, 30, 0.5)"
  glass-edge: "rgba(255, 255, 255, 0.2)"
  glass-edge-hi: "rgba(255, 255, 255, 0.44)"
  field-violet: "#8b4dff"
  field-pink: "#ff47ad"
  field-cyan: "#1fd8ff"
  field-lime: "#b6ff6d"
  text: "#ffffff"
  text-2: "rgba(255, 255, 255, 0.8)"
  text-3: "rgba(255, 255, 255, 0.7)"
  violet: "#a78bfa"
  pink: "#ff7ad9"
  cyan: "#5fe5ff"
  lime: "#b8ff6b"
  amber: "#ffc45c"
  red: "#ff9a8a"
  on-glow: "#0a0716"
typography:
  display:
    fontFamily: "Bricolage Grotesque, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(1.9rem, 3.3vw, 2.85rem)"
    fontWeight: 700
    lineHeight: 1.04
    letterSpacing: "-0.038em"
  title:
    fontFamily: "Bricolage Grotesque, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.4
  table:
    fontFamily: "Bricolage Grotesque, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  meta:
    fontFamily: "Bricolage Grotesque, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.5
  display-mobile:
    fontFamily: "Bricolage Grotesque, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(1.9rem, 9vw, 2.6rem)"
    fontWeight: 700
    lineHeight: 1.04
    letterSpacing: "-0.038em"
  body:
    fontFamily: "Bricolage Grotesque, ui-sans-serif, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "11px"
    fontWeight: 600
    letterSpacing: "0.18em"
  data:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  sm: "10px"
  md: "16px"
  lg: "24px"
  xl: "30px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "10px"
  md: "16px"
  lg: "22px"
  xl: "26px"
  section: "38px"
  rail: "252px"
components:
  panel:
    backgroundColor: "{colors.glass}"
    borderColor: "{colors.glass-edge}"
    rounded: "{rounded.xl}"
  nav-item-active:
    backgroundColor: "rgba(255, 255, 255, 0.16)"
    textColor: "{colors.text}"
    rounded: "{rounded.sm}"
  button-solid:
    backgroundColor: "{colors.lime}"
    textColor: "{colors.on-glow}"
    rounded: "{rounded.pill}"
    height: "42px"
  button-ghost:
    backgroundColor: "rgba(255, 255, 255, 0.04)"
    textColor: "{colors.text-2}"
    borderColor: "rgba(255, 255, 255, 0.18)"
    rounded: "{rounded.pill}"
    height: "40px"
  chip:
    backgroundColor: "rgba(255, 255, 255, 0.06)"
    textColor: "{colors.text-2}"
    borderColor: "rgba(255, 255, 255, 0.18)"
    rounded: "{rounded.pill}"
    height: "40px"
  chip-selected:
    backgroundColor: "{colors.violet}"
    textColor: "{colors.on-glow}"
    rounded: "{rounded.pill}"
  lamp-live:
    backgroundColor: "{colors.lime}"
  input-track-on:
    backgroundColor: "{colors.lime}"
    rounded: "{rounded.pill}"
---

# Design System

> Frontmatter is normative. Prose explains where the tokens go; it never contradicts them.

## Overview

**Creative North Star: "Chrome Aurora."**

A dark glass instrument panel floating over a slow field of colour. The room is
violet, magenta, cyan and a little lime; the console above it is smoked glass with
lit edges, so the colour arrives *through* the interface instead of sitting on top
of it. It is a 3D object only in the shallow sense that counts: layered depth,
specular edges, and a headline that tips a couple of degrees toward the pointer.

The glass is the frame, never the message. Every lamp, chip and badge still carries
a word; state colour appears only after a probe. The vibrancy lives behind the
glass, in a light field that drifts on a 34–47s loop, so a static screenshot never
repeats exactly.

**Visual anti-references:** flat black dashboards with one neon accent; frosted
"AI startup" hero cards over stock mesh gradients; terminal cosplay; glass on every
element until nothing has priority.

**Attribution:** the visual direction was requested by the project owner as a
vibrant 3D glass reference. No markup, code, copy, asset, palette or layout was
taken from that reference, and its address is deliberately not stored in this
repository.

**Desktop studio surfaces:** Tanzir AI Studio reuses these tokens inside a
fixed app shell: the body never scrolls, the rail stays put, one view is shown
at a time and only the main pane scrolls (the masthead panel is not used there;
its endpoint lamps live in Connections). Its chat surface is a centred column —
time-based greeting, starter actions on an empty chat, and a composer card
(28px radius, model picker and skills switch in its bottom bar) pinned to the
foot of the pane — with recent chats in the side rail. Views switch without
page scroll (`Ctrl+1`…`7`, `Ctrl+K` for a new chat). The Connections section is
a two-column preset list plus address/model/API-key form with a
tested-before-save probe; no preset invents a live state, and lamps still
start unknown. The Machine view carries a setup-check list (runtime, WebView2,
Git, long paths, disk, data folder, GPU) whose rows are measured live and say
Ready/Check rather than guessing. Chat answers stream into the transcript as
they arrive; while one is in flight the composer shows Stop instead of a
second Send, and stopping keeps the partial answer in the chat, marked
stopped.

## Colors

The page is one continuous light field: a dark violet ground with four radial
washes and two glossy decorative orbs. Panels sample it through a 68%-opaque
smoked tint plus a 26px backdrop blur, so the colour behind them stays visible but
never interferes with text.

| Token | Value | Role |
|---|---|---|
| `bg` | #0a0618 | Ground, also the panel scrim base |
| `ground-violet` | #2c1068 | Top-left ground wash |
| `ground-magenta` | #5c0f47 | Top-right ground wash |
| `ground-teal` | #062f45 | Bottom ground wash |
| `glass` | rgba(13,9,30,.68) | Panel and rail fill |
| `glass-soft` | rgba(13,9,30,.5) | Command rows, tier bar |
| `glass-edge` | rgba(255,255,255,.2) | Panel borders |
| `glass-edge-hi` | rgba(255,255,255,.44) | Top specular edge, mark rim |
| `field-violet`…`field-lime` | #8b4dff · #ff47ad · #1fd8ff · #b6ff6d | Decorative light only |
| `text` | #ffffff | Headings, primary values |
| `text-2` | rgba(255,255,255,.8) | Body copy, secondary |
| `text-3` | rgba(255,255,255,.7) | Labels, meta, fineprint |
| `violet` | #a78bfa | Distributed fit, decorative ring |
| `pink` | #ff7ad9 | Gradient partner for violet, label dot |
| `cyan` | #5fe5ff | SSD offload fit, checking lamp |
| `lime` | #b8ff6b | Live state, primary action, focus |
| `amber` | #ffc45c | Blocked state, experimental fit, warning copy |
| `red` | #ff9a8a | Down state |
| `on-glow` | #0a0716 | Text on lime / gradient fills |

Contrast, measured against the **brightest wash each token can sit on** (68% tint
over the pure field colour, before blur):

| Pair | Measured | Floor |
|---|---|---|
| `text` on glass (violet wash) | 13.7:1 | 4.5 |
| `text` on glass (cyan wash) | 9.4:1 | 4.5 |
| `text-2` on glass (cyan wash) | 6.7:1 | 4.5 |
| `text-3` on glass (cyan wash) | 5.5:1 | 4.5 |
| `lime` on glass (cyan wash) | 7.9:1 | 4.5 |
| `amber` on glass (cyan wash) | 6.0:1 | 4.5 |
| `red` on glass (cyan wash) | 4.6:1 | 4.5 |
| `on-glow` on `lime` | 14.0:1 | 4.5 |

Rules:

- Colour is state or atmosphere, never decoration on a control that does nothing.
- Lime means "measured live" or "you can act". It is never a default.
- Amber means "blocked by CORS" or "experimental" — both are partial answers.
- No gradient text. No rainbow borders. No glow on type.
- The translucent white ramp (4%–60%) is one system for edges, hovers and scrims;
  the detector reports each literal alpha separately, and that is accepted.
- Accepted findings: the decorative light field (coloured radial glows and the
  glossy orbs) triggers the `dark-glow` / `radial-halo` heuristics by design.
  They are `aria-hidden` atmosphere, never text or controls, and nothing is
  layered on top of a reading. The same layer is used by the desktop studio.
  The studio composer (one form: message field, model picker, send) sits inside
  the chat panel and triggers `nested-cards`; it is a single control bar with a
  flat scrim, not nested content cards, so that finding is accepted too.

## Typography

Two self-hosted variable families. No CDN, no network font request.

- **Bricolage Grotesque** (400–700) — display, UI, body. A narrow, slightly
  engineered grotesque: characterful at 45px, quiet at 15px. One token covers all
  weights because the file is variable.
- **JetBrains Mono** (400–700) — addresses, commands, ports, labels, numerals.
  Monospace is used because the content *is* code and measurement, not as costume.

| Role | Size | Weight | Tracking | Line height |
|---|---|---|---|---|
| Display (h1) | clamp(1.9rem, 3.3vw, 2.85rem) | 700 | -0.038em | 1.04 |
| Section label (h2) | 11px mono | 600 | 0.18em uppercase | 1.4 |
| Node title (h3) | 1rem | 700 | -0.015em | 1.4 |
| Body | 15px | 400 | 0 | 1.6 |
| Table value | 14px | 400 | 0 | 1.5 |
| Data / address | 13px mono | 400 | -0.01em | 1.5 |
| Meta / fineprint | 12px | 400 | 0.02em | 1.6 |
| Micro label | 11px mono | 400–600 | 0.04–0.18em | 1.4 |

Body measure is capped (44–64ch prose, 84ch fineprint). Tabular numerals wherever
figures stack. No functional text below 11px. The mobile h1 is its own fluid token
(clamp(1.9rem, 9vw, 2.6rem)) because the display face needs more size at 390px
than a pure vw scale would give.

## Layout

- Desktop: sticky 252px glass rail (brand, section index, status note, clock) plus
  a content column capped at 1140px, page padding `clamp(16px, 2.4vw, 40px)`.
- ≤1080px: rail 218px, masthead headline stacks above its standfirst, the four-node
  chain becomes 2×2.
- ≤860px: rail becomes a sticky glass bar; content goes full width; lamp strip 2×2.
- ≤620px: the brand leaves the bar and the four sections become equal-width tabs;
  "Hardware & models" shortens to "Models"; chain is one column; tables become
  stacked label/value rows; chips 2-up; command rows stack the copy button.
- Rhythm: 8 / 10 / 16 / 22 / 26 / 38px. Panels are separated by 16px of field, not
  by dividers, because the field is the background that makes glass legible.
- No card grid. Content is a chain, a table, or a list of rows.

## Elevation & Depth

Three planes only:

1. **Field** — fixed, behind everything, decorative (`aria-hidden`).
2. **Panel** — masthead, sections, footer, rail: glass tint + border + specular top
   hairline + two shadows (one neutral, one coloured by the nearest wash).
3. **Row** — hairline or flat scrim inside a panel, never a third glass layer.

The masthead is the only element that moves in 3D: pointer tilt is capped at 2.6°
on `rotateY` and 2.4° on `rotateX`, and is removed for touch and reduced motion.
Nothing is blurred except `backdrop-filter` on glass and the decorative orbs.

## Shapes

- `10px` — nav items and small controls.
- `16px` — command rows, tier bar, raster-in-table cells.
- `24px` — inner surfaces at tablet width, lamp strip corners when it carries one.
- `30px` — outer panels and the rail.
- `999px` — chips, buttons, switches, the mobile bar.
- Lamps and orbs are the only circles. Borders are 1px; the only 2px lines are the
  four colour-coded tops on the chain nodes and the focus ring.
- Icons: one authored 24px glyph (three level bars in a rounded frame) at 1.5–2px
  stroke. No emoji, no icon tiles, no unicode stand-ins.

## Components

**Glass panel** — `--glass` fill, `--glass-edge` border, `--glass-edge-hi` inset
top line, 26px blur with 165% saturation, and two shadows: `0 40px 90px -44px
rgba(0,0,0,.95)` plus a coloured `0 24px 70px -50px` in the wash behind it.

**Specular edge** — a 1px `::before` line across the top of each panel, fading from
transparent through 55% white to transparent. This, not a border, is what reads as
glass thickness.

**Lamp** — 8px dot, 3px translucent ring, plus a 14px coloured shadow when lit.
States: unknown (white 28%), checking (cyan, 900ms step blink), live (lime), down
(red), blocked (amber).

**Chip (hardware profile)** — mono 11px uppercase, 40px tall, pill. Unpressed:
white 6% fill, white 18% border, `text-2`. Pressed: violet→pink gradient, `on-glow`
text, 700 weight, coloured shadow. Clicking the pressed chip clears it;
`aria-pressed` carries the state.

**Button** — 38–40px ghost pill (Probe, Copy) and 42px solid pill (primary). Ghost:
white 4% fill, white 18% border, hover to 12% fill. Solid: lime→cyan gradient,
`on-glow` text, hover lightens, `:active` moves 1px. Disabled: 45% opacity.
Focus: 2px lime ring at 3px offset on every control.

**Switch** — 38×22px track, 16px knob, lime→cyan when on; the whole 40px label is
the hit target.

**State cell** — mono word plus dot: "Not checked", "Checking…", "Live · 12 ms",
"Down · HTTP 502", "Timeout · 2.6 s", "Blocked by CORS".

**Fit badge** — 6px square + mono uppercase word: Fits / SSD path / Distributed /
Experimental / Too large / Pick a profile.

**Command row** — `$` prompt in lime (decorative, `user-select: none`), mono
command, one plain-language line, Copy button that flips to "Copied" for 1.6s and
falls back to `document.execCommand`.

**Table** — no zebra striping, no vertical rules; 1px bottom hairlines, hover to
white 6%. Below 620px every cell becomes a labelled stacked row via `data-label`.

## Motion

One authored moment, plus a field that never quite repeats.

| What | Duration | Easing |
|---|---|---|
| Light-field blobs drift | 34 / 41 / 47 / 38s alternate | ease-in-out |
| Decorative orbs float | 21 / 26s alternate | ease-in-out |
| Conic ring rotation | 40s linear | linear |
| Chain nodes rise in, 70ms stagger | 700ms | cubic-bezier(.16,1,.3,1) |
| Masthead pointer tilt | 400ms return | cubic-bezier(.16,1,.3,1) |
| Lamp "checking" blink | 900ms steps(2) | step |
| Copy confirmation | 1600ms hold | — |

`prefers-reduced-motion: reduce` collapses every animation and transition to
0.001ms, removes the node rise and disables the tilt. Hover lift is suppressed on
touch.

## Do's and Don'ts

- **Do** keep "Not checked" until something measured. Unknown is a valid state.
- **Do** keep the address, the port and the command copyable and exact.
- **Do** let the field show through — the tint is 68%, not 95%.
- **Do** keep one glass layer per panel; use hairlines and scrims inside.
- **Do** keep the mobile bar as four visible tabs; never hide a section behind a
  horizontal scroll with no affordance.
- **Don't** add a fifth accent colour, gradient text, a glow on type, or a neon
  border on every card.
- **Don't** nest a rounded card inside a rounded card — flatten with a hairline.
- **Don't** hide the authorized-use notice; it is part of the product surface.
- **Don't** ship a green lamp without a probe, a model row without a RAM figure, or
  a benchmark this repo cannot verify.
- **Don't** copy code, assets or copy from the reference site the owner pointed at.
