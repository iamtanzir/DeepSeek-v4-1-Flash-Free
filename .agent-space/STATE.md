# STATE

- **Objective:** Ship Tanzir AI Studio as a trustworthy Windows desktop app for the DeepSeek V4.1 Flash free stack (publisher Tanzir Ahmed).
- **Phase:** shipped (v1.8.0 released)
- **Last checkpoint:** 2026-12-21
- **Version:** 1.8.0

## Done (verified)

- Desktop app shell: fixed rail, one view at a time, pane scroll only, composer pinned in Chat, Ctrl+1…7 / Ctrl+K — evidence: commit `4581ca6`, 48 tests, browser render check.
- Streaming chat with Stop (partial answer kept, marked stopped), Copy diagnostics, window geometry memory — evidence: commit `e4dc367`, CI run `49517008365` (tag v1.7.0).
- First-run fix-it card (dead model server → address, Check again, Open Connections, copyable documented start command), probe race fix, studio favicon — evidence: commit `da08925`, CI runs `50747643789` (Studio tests) and `50747642793` (Verify docs), browser check at both connection states.
- One version everywhere enforced by `scripts/verify-docs.sh`; release pipeline `scripts/release.ps1`; CI tests on every push; tag builds the exe artifact.
- Releases: v1.6.2, v1.7.0, v1.8.0 (versioned asset `Tanzir-AI-Studio-Windows-v1.8.0.exe`); live download hash-verified each time.

## Next move

1. Installer (Inno Setup) reading the app version — blocked here: Inno Setup is not installed on this PC, so nothing is shipped untested.
2. Decide the publisher story once: paid OV/EV code-signing certificate, Microsoft Store, or stay unsigned with clear instructions.
3. Update check: a version file on the landing page plus a quiet "new version available" line in the app (no forced update).

## Blockers / not testable here

- `Publisher: Tanzir Ahmed` in SmartScreen needs a public-CA code-signing certificate; self-signed was tried and removed. How to verify: `scripts/sign-exe.ps1 -Pfx cert.pfx`, then check the signature on another PC.
- Inno Setup is not installed on this PC; an installer cannot be built or run here until it is.
