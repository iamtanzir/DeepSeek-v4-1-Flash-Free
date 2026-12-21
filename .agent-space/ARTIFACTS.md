# ARTIFACTS

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| Tanzir AI Studio (Windows exe) | `desktop/dist/Tanzir AI Studio.exe` | 1.9.0 | 12888356 | `46B1CE193DD4DD4FF2A55BBD8A379DEDDD275C6F8DECEE552BE893F4BFE159FE` | PyInstaller `studio.spec` (local venv build) | 61 offline tests; CI run `50806264092` (Studio tests, main) and `50806274739` (tag v1.9.0); hash equals live download (2026-12-21) |
| Release asset | GitHub Release v1.9.0 · `Tanzir-AI-Studio-Windows-v1.9.0.exe` | 1.9.0 | 12888356 | `46B1CE193DD4DD4FF2A55BBD8A379DEDDD275C6F8DECEE552BE893F4BFE159FE` | `gh release create` from the built exe | same bytes as the local build |
| Live download | https://ai-studio.tanzir-ahmed.workers.dev/downloads/Tanzir-AI-Studio.exe | 1.9.0 | 12888356 | `46B1CE193DD4DD4FF2A55BBD8A379DEDDD275C6F8DECEE552BE893F4BFE159FE` | `wrangler deploy` (Worker `ai-studio`) | downloaded and hashed 2026-12-21; matches local |
| Tanzir AI Studio (Windows exe) | `desktop/dist/Tanzir AI Studio.exe` | 1.8.0 | 12878649 | `BAB8291BBDAEE8DE5A39DFA5F261AB995D7B22F0F4989BD307A50D1DA9B0A0BF` | PyInstaller `studio.spec` (local venv build) | 48 offline tests; CI run `50747643789` (Studio tests, main); hash equals live download (2026-12-21) |
| Release asset | GitHub Release v1.8.0 · `Tanzir-AI-Studio-Windows-v1.8.0.exe` | 1.8.0 | 12878649 | `BAB8291BBDAEE8DE5A39DFA5F261AB995D7B22F0F4989BD307A50D1DA9B0A0BF` | `gh release create` from the built exe | same bytes as the local build |
| Live download | https://ai-studio.tanzir-ahmed.workers.dev/downloads/Tanzir-AI-Studio.exe | 1.8.0 | 12878649 | `BAB8291BBDAEE8DE5A39DFA5F261AB995D7B22F0F4989BD307A50D1DA9B0A0BF` | `wrangler deploy` (Worker `ai-studio`) | downloaded and hashed 2026-12-21; matches local |
| Tanzir AI Studio (Windows exe) | `desktop/dist/Tanzir AI Studio.exe` | 1.7.0 | 12877821 | `3355E7B4994326F594E57527470F53F9C7076C54F48B704442B3DC1238A4399D` | PyInstaller `studio.spec` | 48 tests; CI run `49517008365`; live hash matched on 2026-12-15 |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
