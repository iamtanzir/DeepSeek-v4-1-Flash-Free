# HANDOFF

- **Date:** 2026-12-21
- **Commit:** e4dc367

## Done

- v1.7.0 shipped: streaming chat with Stop, Copy diagnostics, window geometry memory.
- Before that: desktop app shell (one view at a time), Connections panel with presets and a tested-before-save probe, setup check in Machine, a single version source, CI tests, release script.

## Verified

- 48 offline tests OK and `scripts/verify-docs.sh` green (2026-12-21).
- CI green: Studio tests run `49517008365` (tag v1.7.0), `49516989734` (main), Verify docs `49516989797` (main).
- Live exe hash equals the local build: `3355E7B4…99D` (12,877,821 bytes).

## Not verified

- SmartScreen showing `Publisher: Tanzir Ahmed` — needs a public-CA certificate; verify by signing with `scripts/sign-exe.ps1 -Pfx` and checking on another PC.
- Window geometry memory in the real window — code is a thin read/write around `window.width/height/x/y`; verify by resizing, closing, reopening.

## Next move

1. First-run wizard on the Chat empty state when no server answers.
2. Decide the signing / Store / unsigned path once.
3. Inno Setup installer that reads the app version.
