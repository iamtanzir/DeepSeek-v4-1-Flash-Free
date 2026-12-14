# Stack Console

A single-page console for this stack: the cloud tier, the local machine, the model
runtimes and the offline agents — addresses, hardware fit, and the exact commands
this repository ships.

Static files. No build step, no framework, no CDN, no telemetry. Fonts are
self-hosted (Bricolage Grotesque + JetBrains Mono).

## Run

```bash
python3 -m http.server 4321 --directory dashboard
# open http://127.0.0.1:4321
```

Then measure the ports:

```bash
bash scripts/stack-status.sh   # writes dashboard/stack.json
```

Reload the page. Without that file the console shows `Not checked` — it never
invents a green lamp.

## What the states mean

| State | Meaning |
|---|---|
| `Not checked` | Nothing was measured in this session. |
| `Checking…` | A probe is in flight (2.6 s timeout). |
| `Live · N ms` | The endpoint answered with 2xx. |
| `Down · HTTP N` | The endpoint answered with a non-2xx status. |
| `Timeout` | No answer inside 2.6 s. |
| `Blocked by CORS` | The server answered but did not allow this origin. Use `scripts/stack-status.sh`. |

A browser cannot always read `127.0.0.1` from a `file://` page or from a server
that sends no CORS header. That is a browser rule, not a stack failure — the
console says so instead of guessing.

## Files

```text
dashboard/
├─ index.html          markup and all static copy
├─ assets/app.css      tokens, layout, components, responsive rules
├─ assets/app.js       hardware profiles, model rows, probes, copy buttons
├─ assets/fonts/       self-hosted woff2 (4 files)
└─ stack.json          written by scripts/stack-status.sh (placeholder committed)
```

## Design

Visual tokens, contrast measurements and component rules: `DESIGN.md` at the
repository root. The direction is "Chrome Aurora": a drifting colour field under
smoked glass. It was specified by the project owner as a vibrant 3D reference; no
code, markup, copy, asset or layout was copied from that reference, and its address
is deliberately not stored in this repository.

## Editing the data

- Hardware profiles and model rows live at the top of `assets/app.js`
  (`TIERS`, `MODELS`). Keep every memory figure inside the claims verified in
  `docs/FINAL-HARDWARE-MODEL-LIST.md`; `scripts/verify-docs.sh` guards the
  repository copy of those claims.
- Endpoint list: `ENDPOINTS` in `app.js` and `TARGETS` in `scripts/stack-status.sh`
  must stay in sync.
- Visual tokens: `DESIGN.md` at the repository root. Change the CSS first, then
  update `DESIGN.md` in the same commit.

## Accessibility

Body text is ≥ 6.8:1 on its surface, all state words are written as text, every
control is a real `<button>` / `<input>` with a 2px amber focus ring, touch targets
are ≥ 40 px, and the one authored animation (the request path lighting in
sequence) is removed under `prefers-reduced-motion`.
