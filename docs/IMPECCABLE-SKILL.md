# Impeccable Skill — Design Standard for Future Apps

Official sources (Apache-2.0, verified 30 Nov 2026):
- GitHub: https://github.com/pbakaus/impeccable (125k+ stars)
- Website/docs: https://impeccable.style/

This doc records the design skill used to build/review every future app UI in
this ecosystem. The full reusable skill lives in the local OpenCode skills
folder (`impeccable` upstream + authored `impeccable-design` wrapper with
`templates/`); this page is the portable reference copy.

## Install

Global for OpenCode (recommended, already set up):

```bash
npx impeccable install -y --providers=opencode --scope=global --force
npx impeccable --version
```

Per-project (optional, vendors the skill into one repo):

```bash
npx impeccable install
# or: npx impeccable install -y --providers=opencode --scope=project
```

Then reload your coding tool (Claude Code, Cursor, Gemini CLI, Codex,
OpenCode, Copilot) and run:

```text
/impeccable init
```

## Bootstrap order for every new app

1. `/impeccable init` — write `PRODUCT.md` (product truth only, never visuals).
2. `/impeccable document` — write `DESIGN.md` by scanning real tokens
   (only when a UI already exists; skip placeholders, never invent tokens).
3. `/impeccable shape <surface>` — plan ONE surface, then build narrow.
4. Steer one move per pass: `bolder`, `quieter`, `distill`, `colorize`,
   `typeset`, `layout`, `animate`, `delight`.
5. `/impeccable critique <target>` — scored heuristic review.
6. `/impeccable audit <target>` — accessibility, performance, responsive (P0–P3).
7. `impeccable detect <changed files>` — deterministic slop/quality scan.
8. `/impeccable live` — browser variant picking on a dev server (localhost only).
9. `/impeccable polish` — final pass + ship checklist.

Templates (in the local `impeccable-design` skill `templates/` folder):
`PRODUCT.template.md`, `DESIGN.template.md`, `QUICKSTART.md`.

## Modes

- **Persuade** — landing/pricing: decide + act, full commitment.
- **Operate** — app/dashboard/tool: restraint, scanability, familiar patterns.
- **Read** — docs/articles: comprehension first.
- **Experience** — portfolio/gallery: artifact leads, chrome recedes.

## Craft floor (never ship slop)

- No Inter-for-everything or purple→blue gradient defaults.
- No cards nested in cards, no gray-on-colour low contrast (< 4.5:1 body).
- No icon tile above every heading, no pill-shaped everything.
- Every interactive element: hover, visible focus, pressed, disabled, error.
- Touch targets ≥ 40px; motion ≤ ~300ms with a purpose.
- Verify rendered result at phone (~390px) and desktop widths — never ship
  from one look. `live` only on localhost; never weaken production CSP for it.

## Credits & legal

Impeccable © pbakaus and contributors — Apache-2.0.
This reference doc © Tanzir Ahmed — MIT. Model/tool trademarks stay with owners.
