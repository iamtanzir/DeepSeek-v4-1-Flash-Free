# Changelog

## [1.1.3] - 2026-11-30

### Added
- `docs/IMPECCABLE-SKILL.md`: official Impeccable links, install commands, init→shape→critique/audit→polish workflow, craft floor for future apps.
- Local OpenCode `impeccable-design` skill templates: `PRODUCT.template.md`, `DESIGN.template.md`, `QUICKSTART.md` (global install verified: `impeccable 4.13.8`, engine `0.1.42`).
- `scripts/verify-docs.sh` checks for the Impeccable reference and official links.

## [1.1.2] - 2026-11-29

### Added
- `agent-automation/`: AgenticSeek + n8n + Ollama offline automation guide, config template, setup scripts.
- Corrected model tags, hardware tiers, n8n Ollama credential URL, and AgenticSeek `.env` setup.
- Verified against official AgenticSeek and n8n documentation.
- Added `start-cyber-models.sh` endpoint starter (HIDra llama.cpp `:8081`, LOREA MLX `:8080`) and endpoint table.
- Added `agent-automation/UNIFIED-OFFLINE-STACK.md`: Nod (n8n Labs, Apache-2.0) as optional layer, tool-call + 64K context requirement, corrected architecture.
- Added verified architectural pitfalls: AgenticSeek Docker host networking, HIDra/LOREA separate endpoints, Nod sleep/single-owner limit, tool-call model requirement.
- Added Unsloth 1017 Engram memory path (128–145 GB RAM + n-gram on SSD) alongside legacy 288 GB full-weight build.

## [1.1.1] - 2026-11-29

### Fixed
- Corrected `multi-agent` hardware claim: `128GB+` is not enough for DeepSeek 4.1 Flash; now `288GB+` for flagship, `32GB+` for 30B-class models.
- Removed invalid `ollama pull deepseek-v4.1-flash` command from `multi-agent` setup; documented GGUF/SSD/API paths instead.
- Clarified 3-Mac role cluster vs Apple's 4-Mac tensor-parallel cluster; added Apple MLX reference link.
- Added `mac-512gb` profile to `router-config.json` for flagship and Muse Spark.
- Clarified `mac-256gb` runs 30B-class models only, not the 552B/816B flagship.
- Fixed "Mac Studio runs all models" wording to require 512GB+.
- Fixed Muse Spark memory wording: single 512GB, or 2× M5 Ultra (512GB each); Apple used 4× M5 Ultra for the 36.73 tok/s benchmark.
- Fixed InferSSD wording from absolute "world's fastest" to vendor-claimed high-speed engine.
- Scoped "No login required" to the lite stack; documented Cloudflare Access login requirement.
- Added 30B-class hardware table to README and Bangla guide.
- Fixed Colab note: notebook runs `deepseek-r1:8b`, not V4.1-Flash.
- Fixed backup script defaults: models are now excluded unless `--include-models` is passed.
- Added CRLF guard and GitHub Linguist rules in `.gitattributes`.
- Updated Bangla guide DOCX to v1.2.0 with all new sections.

### Added
- `scripts/verify-docs.sh` documentation hygiene checker.
- `.github/workflows/verify-docs.yml` CI check.
- `docs/SSD-OFFLOAD-RUNTIME.md` low-memory flagship runtime guide.
- `scripts/infer-ssd-setup.sh` and `.ps1`.
- `multi-agent/CLUSTER-GUIDE.md`.
- `offline-ai-studio/MAC-OFFLINE-SETUP.md` Mac-only guide.
- `docs/HARDWARE-SOFTWARE.md` and `docs/FINAL-HARDWARE-MODEL-LIST.md`.
- `multi-agent/router.py` and `router-config.json` capability router.
- `CHANGELOG.md`.

## [1.1.0] - 2026-11-08

### Added
- Honest 3-path setup: free forever, high-end local, API.
- Localhost mode and security fixes.
- Multi-agent council architecture and MCP config.
- Offline AI Studio with Mac and NVIDIA setup scripts.
- Qwen3-Coder-30B support.
- InferSSD SSD-offload runtime notes.
- Apple M6/M5 Ultra hardware verification.
- 3-Mac role cluster profile.
