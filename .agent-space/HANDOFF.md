# HANDOFF

- **Date:** 2026-12-21
- **Commit:** 92ae3c9

## Done

- v1.9.0: document/picture attachments, code blocks with Copy, Jina preset.
- v1.8.0 before it: first-run fix-it card, probe race fix, favicon.
- Agent Space kept current at every release.

## Verified

- 61 offline tests OK; `scripts/verify-docs.sh` green; `node --check` on the studio JS.
- CI green: main `50806264092` (Studio tests) and `50806263937` (Verify docs); tag v1.9.0 run `50806274739` (Studio tests + exe artifact).
- Live exe hash equals the local build: `46B1CE19…59FE` (12,888,356 bytes); release asset `Tanzir-AI-Studio-Windows-v1.9.0.exe`.
- Browser check against a stub server: file chip, picture chip, send clears chips, stored markers `[image] [file: notes.txt]`, code block plus Copy button, no console errors. Jina preset fills `https://api.jina.ai/v1` + `jina-vlm`.

## Not verified

- The Jina API itself (no key in this session) — verify by saving the preset with a real key and testing the connection.
- SmartScreen publisher name (needs a public-CA certificate).
- Native file picker (cannot be automated; the attach path behind it was exercised with real File objects).
- Window geometry memory in the real window.

## Next move

1. Update check: version file on the landing page + a quiet in-app notice.
2. Installer once Inno Setup is on the PC.
3. Decide the signing / Store / unsigned path.
