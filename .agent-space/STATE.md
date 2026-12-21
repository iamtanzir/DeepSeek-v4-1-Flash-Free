# STATE

- **Objective:** Ship Tanzir AI Studio as a trustworthy Windows desktop app for the DeepSeek V4.1 Flash free stack (publisher Tanzir Ahmed).
- **Phase:** shipped (v1.7.0 released) · planning the next slice
- **Last checkpoint:** 2026-12-21
- **Version:** 1.7.0

## Done (verified)

- Desktop app shell: fixed rail, one view at a time, pane scroll only, composer pinned in Chat, Ctrl+1…7 / Ctrl+K — evidence: commit `4581ca6`, 48 tests, browser render check.
- Streaming chat with Stop (partial answer kept, marked stopped), Copy diagnostics, window geometry memory — evidence: commit `e4dc367`, CI run `49517008365` (Studio tests, tag v1.7.0), live browser check against a stub server.
- One version everywhere (app, exe version resource, top changelog) enforced by `scripts/verify-docs.sh`.
- Release pipeline: `scripts/release.ps1`, CI tests on every push, tag builds the exe artifact.
- v1.7.0 GitHub Release and live download hash-verified: `3355E7B4…99D` (local = site = live).

## Next move

1. First-run wizard: when no model server answers, the Chat empty state becomes a fix-it card (start Ollama / use FreeLLMAPI / open Connections).
2. Decide the publisher story once: paid OV/EV code-signing certificate, Microsoft Store, or stay unsigned with clear instructions.
3. Package an installer (Inno Setup) instead of a raw exe, reading the version from the app.

## Blockers / not testable here

- `Publisher: Tanzir Ahmed` in SmartScreen needs a public-CA code-signing certificate; self-signed was tried and removed. How to verify: `scripts/sign-exe.ps1 -Pfx cert.pfx`, then check the signature on another PC.
