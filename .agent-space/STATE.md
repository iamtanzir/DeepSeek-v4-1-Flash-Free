# STATE

- **Objective:** Ship Tanzir AI Studio as a trustworthy Windows desktop app for the DeepSeek V4.1 Flash free stack (publisher Tanzir Ahmed).
- **Phase:** shipped (v1.9.0 released)
- **Last checkpoint:** 2026-12-21
- **Version:** 1.9.0

## Done (verified)

- Attachments: DOCX/XLSX/PPTX and text files read on this PC, pictures sent as image parts, code blocks with Copy, Jina preset — evidence: commit `92ae3c9`, 61 tests, CI runs `50806264092` / `50806263937` (main) and `50806274739` (tag v1.9.0), browser check against a stub server.
- Desktop app shell (one view at a time), Connections with presets and a tested-before-save probe, setup check, first-run fix-it card, streaming chat with Stop, diagnostics copy, window memory.
- One version source enforced by `scripts/verify-docs.sh`; release pipeline `scripts/release.ps1`; CI tests every push; tags build the exe artifact.
- Releases v1.6.2 → v1.9.0; every published exe hash-verified against the live download.

## Next move

1. Update check: a version file on the landing page plus a quiet "new version available" line in the app (no forced update).
2. Installer (Inno Setup) reading the app version — needs Inno Setup on the PC first.
3. Decide the publisher story once: paid OV/EV code-signing certificate, Microsoft Store, or stay unsigned with clear instructions.

## Blockers / not testable here

- `Publisher: Tanzir Ahmed` in SmartScreen needs a public-CA code-signing certificate. How to verify: `scripts/sign-exe.ps1 -Pfx cert.pfx`, then check the signature on another PC.
- Inno Setup is not installed on this PC, so no installer can be built or run here.
- The Jina API itself was not called (no key in this session); the preset and the image request shape were verified against a local stub and the documented OpenAI-compatible endpoint.
