# HANDOFF

- **Date:** 2026-12-21
- **Commit:** da08925

## Done

- v1.8.0 shipped: first-run fix-it card, probe race fix, studio favicon.
- v1.7.0 before it: streaming chat with Stop, Copy diagnostics, window memory.
- Agent Space opened and kept current (this folder).

## Verified

- 48 offline tests OK; `scripts/verify-docs.sh` green; `node --check` on the studio JS.
- CI green: Studio tests `50747643789` and Verify docs `50747642793` on main; tag v1.8.0 run `50747651283` (Studio tests + exe artifact).
- Live exe hash equals the local build: `BAB8291B…0BF` (12,878,649 bytes); release asset `Tanzir-AI-Studio-Windows-v1.8.0.exe`.
- Fix-it card checked in a real browser: hidden while the stub answers, shown with `ollama serve` when 11434 is dead; console free of errors.

## Not verified

- SmartScreen showing `Publisher: Tanzir Ahmed` — needs a public-CA certificate; verify by signing with `scripts/sign-exe.ps1 -Pfx` and checking on another PC.
- Window geometry memory in the real window — code is a thin read/write around `window.width/height/x/y`; verify by resizing, closing, reopening.
- Installer — Inno Setup is not installed on this PC, so none was written or run.

## Next move

1. Install Inno Setup, then a versioned installer that reads the app version.
2. Decide the signing / Store / unsigned path once.
3. Update check: version file on the landing page + a quiet in-app notice.
