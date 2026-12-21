# ARTIFACTS

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| Tanzir AI Studio (Windows exe) | `desktop/dist/Tanzir AI Studio.exe` | 1.7.0 | 12877821 | `3355E7B4994326F594E57527470F53F9C7076C54F48B704442B3DC1238A4399D` | PyInstaller `studio.spec` (local venv build) | 48 offline tests; CI run `49517008365` (Studio tests, tag v1.7.0); hash equals site and live download (2026-12-21) |
| Landing page payload | `site/downloads/Tanzir-AI-Studio.exe` | 1.7.0 | 12877821 | `3355E7B4994326F594E57527470F53F9C7076C54F48B704442B3DC1238A4399D` | `scripts/build-site.ps1` | hash equals the desktop build (2026-12-21) |
| Live download | https://ai-studio.tanzir-ahmed.workers.dev/downloads/Tanzir-AI-Studio.exe | 1.7.0 | 12877821 | `3355E7B4994326F594E57527470F53F9C7076C54F48B704442B3DC1238A4399D` | `wrangler deploy` (Worker `ai-studio`) | downloaded and hashed 2026-12-21; matches local |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
