# Changelog

## [1.9.0] - 2026-12-21

### Added
- **Attachments in the chat**: attach a document (Word DOCX, Excel XLSX, PowerPoint PPTX, or any text/code file, up to 4 MB) and it is read on this PC by `studio/attach.py` (standard library: the Office XML inside the zip container) and sent with the next message as text; attach a picture (PNG/JPEG/WebP/GIF) and it is sent as an OpenAI-style image part, so vision models can read it. The saved chat keeps a short marker (`[image]`, `[file: name]`) instead of the bytes.
- **Code blocks in answers**: fenced code from the model renders as a block with its language and a **Copy** button. Only `textContent` is used, so model output cannot inject HTML.
- **Jina AI preset** in Connections (`https://api.jina.ai/v1`, model `jina-vlm`): their 2.4B vision-language model speaks the OpenAI API and has a free key. Their `jina-decision-v1` is a separate decision endpoint (`/v1/decisions`), not a chat model, so it is documented but not wired into chat.
- `POST /api/attach` (token-guarded, 8 MB body cap) with per-route body limits; pictures are validated as data URLs (PNG/JPEG/WebP/GIF, about 3 MB).

## [1.8.0] - 2026-12-21

### Added
- **First-run fix-it card** in Tanzir AI Studio's Chat view: when the saved model server does not answer, the empty chat says which address failed and offers **Check again**, **Open Connections**, and (for documented servers) a copyable start command (`ollama serve`, `free-llm`, or the cyber-model script). It disappears as soon as the server answers; a probe that cannot tell leaves it hidden instead of claiming "down".
- A favicon for the studio UI, so the window's console stays free of 404 noise.

### Fixed
- A slow, older connection probe could overwrite a newer result; only the answer for the currently saved address is applied.

## [1.7.0] - 2026-12-15

### Added
- **Streaming chat** in Tanzir AI Studio: `POST /api/chat/stream` sends the model's answer as server-sent events and the chat renders it as it arrives, with a **Stop** button that keeps the partial answer (marked stopped). A server that does not stream still works through a one-shot fallback; `/api/chat` is unchanged.
- **Copy diagnostics** in the Machine view: app version, machine facts, model server and the setup-check rows as clipboard text, for support.
- The desktop window remembers its size and position between runs (`window.json` in the app data folder, clamped to a usable minimum).

## [1.6.2] - 2026-12-15

### Changed
- One version everywhere: the app, the exe version resource and the top changelog entry now carry the same number (this release is the first with a git tag, `v1.6.2`). `scripts/verify-docs.sh` fails if they drift apart. No behaviour changed.

### Added
- CI: desktop tests and a JS syntax check run on every push/PR (Windows), and a tagged push builds the exe as a workflow artifact.
- `scripts/release.ps1`: runs the tests and doc checks, builds the exe and the site, and prints the tag/deploy steps.

## [1.6.1] - 2026-12-15

### Added
- **Setup check** in Tanzir AI Studio's Machine view (`GET /api/setup`): live prerequisite diagnostics — Python runtime, WebView2 runtime, Git, Windows long paths, disk at the model folder, studio data folder writability, and NVIDIA GPU presence — each row measured on this PC with an honest Ready/Check state. Nothing is installed or changed. Pattern studied from the reference app's installer diagnostics; implementation is original stdlib code.

## [1.6.0] - 2026-12-15

### Changed
- Tanzir AI Studio now behaves as a desktop app shell instead of a scrolling web page: fixed side rail, one view at a time (Chat, Connections, Machine, Models, Skills, Weight library, Transfers), only the main pane scrolls, and the chat composer is pinned to the foot of the Chat view. The marketing masthead is gone from the studio; its endpoint lamps moved into Connections, and the authorized-use warning, publisher and version moved into the rail foot.
- View switching replaces anchor scrolling: rail clicks, in-page links, `Ctrl+1`…`Ctrl+7` and `Ctrl+K` (new chat) switch panes, the window title follows the view, and the hash still deep-links a view on reload. The textarea no longer shows a browser resize handle.

## [1.5.1] - 2026-12-15

### Added
- `docs/FREE-LLM-ROUTER.md` now covers the three linked free-LLM projects honestly: the Free-LLM Router (nejib1/Free-LLM, port 4000, scale updated to its advertised 470+ models / 82 providers, plus its Agent Skill pull URL), FreeLLMAPI (tashfeenahmed/freellmapi, local gateway on port 3001 with a unified dashboard key, monthly free catalog snapshot vs paid same-day updates), and awesome-freellm-apis (open-free-llm-api, 298+ free APIs from 23 providers) as the directory where provider keys come from.
- Tanzir AI Studio **Connections** gains a FreeLLMAPI preset (`127.0.0.1:3001/v1`); a test result now also lights the matching preset row. Pick one gateway — presets for both exist because they listen on different ports.

## [1.5.0] - 2026-12-15

### Added
- Tanzir AI Studio chat surface reshaped after the owner's reference screenshots (original code and styling, Chrome Aurora tokens kept): time-based greeting ("Good morning, Tanzir" and the other dayparts), a centred composer card with a model picker populated from the local registry, starter actions on an empty chat, and recent chats in the side rail (a collapsible copy on narrow screens).
- **Connections** section in the studio: presets for Ollama, HIDra, LOREA, the Free-LLM Router (`auto`) and a custom OpenAI-compatible address, plus a **Test connection** probe (`POST /api/settings/test` against `/models`) that lists the server's models without saving anything. **Connect & save** stores the address, model and optional API key (DPAPI-encrypted, unchanged).

## [1.4.1] - 2026-12-14

### Changed
- Removed the published SHA-256 checksum file from the landing page at the owner's request; the download link no longer references it.

## [1.4.0] - 2026-12-14

### Added
- **Skill pull** in Tanzir AI Studio: paste a SkillsLLM page, an mdskills page, a GitHub repository or any public SKILL.md link and the studio fetches the document (Agent Skills format), extracts short rules and offers them for approval. Kept rules are tagged `pulled`, remember their origin and are injected into the next request, so the model uses them in real time.
- GitHub repositories without a root SKILL.md are searched through the tree API, preferring the path that matches the page slug.
- `origin` on skills (shown as the source host), and `source: pulled`.

### Security
- Pulls accept only `https://`, cap documents at 256 KB (directory pages and trees at 2 MB), read text only and never execute bundled scripts.
- Server: closed browser connections no longer print tracebacks.

## [1.3.3] - 2026-12-14

### Security
- API key encrypted at rest with Windows DPAPI (`studio/secret.py`); a copied `settings.json` cannot be read on another account or PC. Non-Windows stores an explicit `plain:` value instead of pretending.
- The studio server now validates the `Host` header (`127.0.0.1`, `localhost`, `::1`) to block DNS-rebinding requests.
- HTML responses carry a strict Content-Security-Policy, `X-Frame-Options: DENY` and `Referrer-Policy: no-referrer`; the public landing page gets the same headers through `site/_headers`.
- Verified: there is no SQL database in this project (JSON stores only), so no SQL-injection surface; path traversal, token checks and the static file root are covered by tests (32 offline tests total).

## [1.3.2] - 2026-12-14

### Added
- `scripts/sign-exe.ps1`: Authenticode signing for the desktop build (`-Pfx`, `-Thumbprint`, `-Verify`), with SHA-256 and a timestamp server. A trusted code-signing certificate is the only way to change SmartScreen's `Publisher: Unknown publisher`; the version resource is not a publisher identity.
- `scripts/build-site.ps1` now also writes `site/downloads/SHA256SUMS.txt`, and the landing page links it so a download can be verified before running.

### Notes
- The publisher identity is locked as **Tanzir Ahmed**: the app constant, the exe version resource, the landing page, and a `verify-docs.sh` guard.
- A self-signed `CN=Tanzir Ahmed` certificate was tried and then removed from the PC on request; the published .exe is unsigned again and SmartScreen shows `Unknown publisher`. A certificate from a public CA is the only way to change that; `scripts/sign-exe.ps1 -Pfx` / `-Thumbprint` is ready for it.

## [1.3.1] - 2026-12-14

### Added
- `site/`: static landing page ("Chrome Aurora", self-hosted fonts) with one **Download for Windows** button that serves the portable `.exe` as an attachment, plus an honest "not published yet" state when the file is missing.
- `wrangler.jsonc` + `scripts/build-site.ps1`: deploy to Cloudflare Workers static assets or Pages; the 12 MB executable is copied at build time and stays out of git.
- `site/_headers`: `Content-Disposition: attachment` for the executable.
- `site/assets/icon.svg`: the studio mark as the browser-tab icon.

### Notes
- Only the page and the download can live on Cloudflare. The app is a Windows desktop program and the models stay on the user's machine.
- The executable is not code-signed yet, so Windows SmartScreen may warn on first run.
- Live at https://ai-studio.tanzir-ahmed.workers.dev; the deployed executable was checked against the local build by SHA-256.
- The page footer links developer support (supportkori.com/tanzirahmed) instead of repeating the repository URL.

## [1.3.0] - 2026-12-14

### Added
- Tanzir AI Studio (desktop) can now **chat with any OpenAI-compatible model server** (Ollama, llama.cpp, MLX, Free-LLM router, remote API): saved conversations, per-chat history, editable server address and model name.
- **Skill memory that persists**: explicit rules you teach in a message ("always …", "never …", "remember …", Bangla equivalents) are stored and injected into the system prompt of every later request. Skills can be added by hand, pinned, deleted, scoped to one model, or proposed by the model from the current chat and approved one by one.
- Skills, chats and settings are plain local JSON in `%LOCALAPPDATA%\TanzirAIStudio\data` (override with `TANZIR_STUDIO_DATA`); nothing is uploaded.
- `desktop/tests/`: 23 offline unit tests (skill store, rule extraction, prompt building, chat store, settings validation, OpenAI client against a stub server).

### Notes
- Self-improvement is memory, not weight training: the model file never changes; the instructions it receives do.
- Verified in the browser at 390, 980 and 1366 px; the packaged exe launches and its API refuses requests without the session token.

## [1.2.1] - 2026-12-14

### Fixed
- Re-verified model figures against the official Unsloth model guides: DeepSeek-V4.1-Flash-1017 UD-Q4_K_XL is 500.7 GB (Q8 lossless 508.4 GB) and runs on 128 GB+ RAM (64 GB slower) with Engram SSD offload; the old 414 GB / 448 GB figures were stale.
- Muse Spark Open 816B is a Meta model (816B total / 42.7B active, 1M context, multimodal input), not an "Apple reference model"; the Apple MLX link stays attached only to the 36.73 tok/s 4× M5 Ultra benchmark.
- Muse Spark memory now follows the official table: 2-bit 250–316 GB fits 256 GB, 4-bit 512 GB, 8-bit 870–950 GB (was "512 GB+ only" / "not verified").
- Stack Console fit logic: a partial `special` map no longer forces "Too large" on every other profile (Muse showed Too large even on 512 GB).

### Added
- `docs/FREE-LLM-ROUTER.md`: optional third-party Free-LLM Router (local `http://localhost:4000/v1`, model `auto`) with install commands for Windows, macOS/Linux, npm and Docker, OpenCode/Open WebUI wiring, and honest limits.
- `scripts/verify-docs.sh` guards the router doc (install command, endpoint, "third-party" wording).

## [1.2.0] - 2026-12-14

### Added
- `dashboard/`: static **Stack Console** — one page for the cloud tier, local tier, runtimes and offline agents. No build step, no CDN, self-hosted fonts, no telemetry.
- Live endpoint probes for Ollama `:11434`, HIDra `:8081`, LOREA `:8080`, n8n `:5678`, with honest `Not checked` / `Blocked by CORS` / `Timeout` states.
- Hardware-fit table for all eight `router-config.json` profiles: selecting a chip marks each model Fits / SSD path / Distributed / Experimental / Too large.
- `scripts/stack-status.sh`: probes the four ports with curl and writes `dashboard/stack.json` so the console can show real status when the browser is blocked by CORS.
- `PRODUCT.md` and `DESIGN.md` (Impeccable workflow): product truth, and the "Chrome Aurora" design system — smoked glass over a drifting light field, with normative tokens and measured contrast ratios.
- `scripts/verify-docs.sh` guards the console: required files, no external fonts/CDN, ports in sync with the status script, lamps start `unknown`.
- `desktop/`: **Tanzir AI Studio**, a Windows desktop app (WebView2 window + loopback server, publisher Tanzir Ahmed): machine facts, resident-fit verdict, installed-Ollama list, endpoint probes, repository inspection before download, and resumable weight downloads with progress, speed and cancel. Token-guarded API, `127.0.0.1` only, PyInstaller build (`studio.spec`) with generated icon and version resource.

### Notes
- Design verified at 390 px, 820 px, 1000 px and 1366 px; `impeccable detect` reports no warnings; `prefers-reduced-motion` supported.
- The console never renders a green lamp without a probe or a `stack.json` measurement.
- The visual direction was requested by the owner; no code, assets or copy from the reference product was used, and its address is not stored here.
- The studio was verified at 390, 980 and 1366 px; the packaged exe launches, serves the UI and returns 403 on the API without its token.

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
