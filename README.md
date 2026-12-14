<div align="center">

<!-- docs/banner.svg rendered as an image; inline version below is the no-file fallback -->
<img src="./docs/banner.svg" alt="DeepSeek Free — v4.1 Flash &amp; Coder banner" width="100%" />

<!-- INLINE SVG FALLBACK (disabled to avoid duplicate banner; docs/banner.svg is rendered above)
<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 1200 240" role="img">
  <rect width="1200" height="240" fill="#0b1020"/>
  <text x="600" y="75" text-anchor="middle" dominant-baseline="middle"
        font-family="system-ui, -apple-system, sans-serif" font-size="46" font-weight="bold" fill="#ffffff">
    DeepSeek Free — v4.1 Flash &amp; Coder
  </text>
  <text x="600" y="135" text-anchor="middle" dominant-baseline="middle"
        font-family="system-ui, -apple-system, sans-serif" font-size="20" fill="#22d3ee">
    Cloud (Oracle) + Local (Mac Studio M5 Ultra) + Fully Offline (AgenticSeek &amp; n8n)
  </text>
  <text x="600" y="185" text-anchor="middle" dominant-baseline="middle"
        font-family="system-ui, -apple-system, sans-serif" font-size="18" fill="#a5b4fc">
    Zero Investment • Lifetime Use • SSD-Offload for 552B Models
  </text>
</svg>
INLINE SVG FALLBACK END -->

# DeepSeek Free — v4.1 Flash & Coder

**A free, lifetime, self-hosted AI stack: Ollama + Open WebUI + Cloudflare Tunnel + R2 backup.
Works on an 8 GB laptop or the Oracle Always Free VM. Optional high-end local mode for the real 552B DeepSeek-V4.1-Flash. Zero investment, copy-paste only.**

[![GitHub](https://img.shields.io/badge/🚀_GITHUB-iamtanzir%2FDeepSeek--v4--1--Flash--Free-22d3ee?style=for-the-badge&logo=github&logoColor=white)](https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free)
[![Version](https://img.shields.io/badge/version-1.1.2-8b5cf6?style=for-the-badge)](https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free/releases)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge)](./LICENSE)
[![Setup](https://img.shields.io/badge/setup-one--command-f472b6?style=for-the-badge)](#-quick-start)
[![Cost](https://img.shields.io/badge/cost-$0_lifetime-0ea5e9?style=for-the-badge)](#-cost--limits)
[![Free](https://img.shields.io/badge/Free-No_subscription_·_No_login_required-FFDD00?style=for-the-badge&labelColor=111827)](#-free--no-subscription)

**Free · No subscription · No login required (lite stack only)** — for the lite stack (Ollama + Open WebUI + Oracle Always Free). Flagship local needs hardware only. A public tunnel with Cloudflare Access requires login.

[**📘 বাংলা গাইড**](./docs/SETUP-BANGLA.md) · [**📄 Word**](./DeepSeek-V4.1-Flash_Free_Lifetime_Setup_Bangla_Guide.docx) · [**🐞 Report a bug**](https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free/issues) · [**💖 Support**](https://www.supportkori.com/tanzirahmed)

</div>

---

## ⚠️ Read this before you download 400 GB

DeepSeek-V4.1-Flash is a **552B-parameter Mixture-of-Experts model** (763B total
weights, 8B active per token). It is not a 24 GB model.

| Model | Download | Min RAM/VRAM | Notes |
|---|---|---|---|
| DeepSeek-V4.1-Flash `UD-IQ1_M` | ~259 GB | 288 GB | community 552B build |
| DeepSeek-V4.1-Flash `UD-Q4_K_XL` | ~501 GB | ~512 GB+ | Unsloth GGUF (official docs: Q4 500.7 GB, Q8 lossless 508.4 GB) |
| **Muse Spark Open 816B · UD-Q4_K_XL** | **~493 GB** | **512 GB+ single, or 2× M5 Ultra (512 GB each)** | Meta model (816B total / 42B active); 2-bit UD-IQ2_XXS fits 256 GB, 4-bit 512 GB, 8-bit 900 GB. Apple's speed benchmark used 4× M5 Ultra → 36.73 tok/s. Source: https://machinelearning.apple.com/research/mlx-distributed-inference |
| `MXFP4` | ~708 GB | 768 GB | highest precision |

> 💡 A low-memory SSD-offload runtime can run 763B/816B models with 16–24 GB
> memory + ~520 GB NVMe, at much lower speed. See [`docs/SSD-OFFLOAD-RUNTIME.md`](./docs/SSD-OFFLOAD-RUNTIME.md). No external product link is stored here.
>
> 30B-class project models (HIDra-30B GGUF, LOREA-30B MLX, Qwen3-Coder-30B) need
> ~18 GB storage and 16–32 GB memory; they run fully resident on Mac 32GB+ or
> NVIDIA 24GB and do not need SSD offload. Device mapping is in the same doc.
>
> **InferSSD — "The world's fastest SSD inference engine"** is a vendor marketing
> claim, not an independently verified fact. It indexes expert weights on SSD,
> streams cache misses into memory on demand, and schedules CPU/GPU work around
> weight residency. Vendor-published decode speedups reach 17.8× vs llama.cpp on
> DGX Spark; **not independently benchmarked here**.
>
> **Run it here:** `./scripts/infer-ssd-setup.sh deepseek serve` →
> `http://127.0.0.1:8080/v1` (OpenAI-compatible, no auth). Full guide in the doc above.

The old version of this repo told people to run `ollama pull deepseek-v4.1-flash`
on a 24 GB Oracle VM. That never worked: Ollama only publishes `:cloud` tags for
that model, and no free VM can hold the weights. This version fixes that.

**What the free tier actually runs:** `deepseek-r1:8b` (DeepSeek's official
open reasoning model, ~5.2 GB, 8 GB RAM). It is excellent for chat, reasoning,
Bangla/English, and code. If you want the exact V4.1-Flash model, use the
**flagship local** mode on a workstation or the **API** mode on any device.

---

## 🤖 Multi-Agent Council (Sub-Agent + Aggregator)

All models run in parallel, best answer is picked, final feedback goes to the main chat box — self-hosted AI studio. Architecture + MCP config + setup: [`multi-agent/README.md`](./multi-agent/README.md). Device profiles include `mac-12gb`, `mac-32gb`, `mac-256gb`, `infer-ssd`, and the 3-Mac role cluster `mac-cluster-3` ([`CLUSTER-GUIDE.md`](./multi-agent/CLUSTER-GUIDE.md)).

---

## 🤖 AgenticSeek + n8n + Ollama (Offline Automation)

Brain + hands + model server — fully local after first download. AgenticSeek plans/browses/codes, n8n triggers and connects workflows, Ollama serves models. Full corrected guide: [`agent-automation/README.md`](./agent-automation/README.md). Optional Nod (n8n Labs research preview) + full unified architecture: [`UNIFIED-OFFLINE-STACK.md`](./agent-automation/UNIFIED-OFFLINE-STACK.md).

> Verified pitfalls: `OLLAMA_CONTEXT_LENGTH=65536` + tool-call model required for Nod; AgenticSeek-in-Docker needs `host.docker.internal`; HIDra/LOREA use separate endpoints (`:8081`/`:8080`); DeepSeek 1017 Engram GGUF runs on 128 GB+ RAM (64 GB slower) with n-gram on SSD (legacy full-weight build still needs 288 GB).

> **Unsloth or Guaardvark?** Unsloth downloads/runs/trains models; Guaardvark is the all-in-one studio. Decision table: [`docs/UNSLOTH-VS-GUAARDVARK.md`](./docs/UNSLOTH-VS-GUAARDVARK.md). Optional Guaardvark add (no replacement): [`docs/GUAARDVARK-OPTIONAL.md`](./docs/GUAARDVARK-OPTIONAL.md). HIDra/LOREA stay in the authorized red-team / CTF / lab boundary.

> **App design standard:** Impeccable (Apache-2.0) — `npx impeccable install`, then `/impeccable init` → `shape` → `critique`/`audit`/`detect` → `polish`. Guide: [`docs/IMPECCABLE-SKILL.md`](./docs/IMPECCABLE-SKILL.md).

---

## 🖥️ Stack Console (designed dashboard)

One static page that shows the whole stack — cloud tier, local machine, runtimes,
agents — with the real addresses this repo ships, a hardware-fit table for all eight
profiles, and the exact commands with copy buttons.

```bash
python3 -m http.server 4321 --directory dashboard   # open http://127.0.0.1:4321
bash scripts/stack-status.sh                        # measure the four ports
```

Status is **probed, never invented**: a lamp only turns green after the endpoint
answered, and the console shows `Not checked` / `Blocked by CORS` honestly when the
browser cannot reach a port. No build step, no CDN, self-hosted fonts.

The interface is a glass console over a drifting colour field — "Chrome Aurora".
Every token, the depth rules and the measured contrast ratios are in `DESIGN.md`.

Design system: [`DESIGN.md`](./DESIGN.md) · product truth: [`PRODUCT.md`](./PRODUCT.md) ·
usage and states: [`dashboard/README.md`](./dashboard/README.md).

---

## 🖥️ Tanzir AI Studio (Windows desktop app)

The same stack as a native desktop app: a WebView2 window around a loopback
server. It chats with any OpenAI-compatible model server, keeps the skills you
teach it (and injects them into later prompts), measures this PC, shows which
models fit resident, lists what Ollama already has, inspects a model repository
before downloading, and fetches weights with resumable transfers. Publisher:
**Tanzir Ahmed**.

```powershell
cd desktop
pip install -r requirements.txt
python app.py                    # window
python -m PyInstaller studio.spec --noconfirm   # build the .exe
```

Local-only by design: binds `127.0.0.1`, token-guards every API call, no
telemetry. Full guide: [`desktop/README.md`](./desktop/README.md).

---

## 🌐 Landing page & download button

`site/` is a static page (Chrome Aurora style, self-hosted fonts) with one
**Download for Windows** button. The button serves
`site/downloads/Tanzir-AI-Studio.exe` as an attachment; if the file is not in the
deployment yet, the page says so instead of pretending.

```powershell
powershell -File scripts/build-site.ps1   # copies the built .exe into site/downloads + writes SHA256SUMS
npx wrangler deploy                       # Cloudflare Workers static assets (ai-studio worker)
# or: npx wrangler pages deploy site      # Cloudflare Pages
```

`wrangler.jsonc` points at `site/`. Live deployment:
**https://ai-studio.tanzir-ahmed.workers.dev** (Workers static assets).
The .exe (12 MB) is not committed; it is
built from `desktop/studio.spec` and copied by the script. Only the landing page
and the download can live on Cloudflare: the desktop app itself runs on Windows,
and the models stay on the user's PC.

**The .exe is not code-signed**, so SmartScreen says `Publisher: Unknown publisher`.
The publisher name is locked as Tanzir Ahmed in the app, the exe version
resource and the landing page (`scripts/verify-docs.sh`), but Windows only shows
it when the file is signed by a certificate it trusts. A self-signed certificate
was tried and removed from this PC on request; the script is ready for a real
one: `powershell -File scripts/sign-exe.ps1 -Pfx cert.pfx` (or `-Thumbprint`),
then rebuild the site and redeploy. Until then, verify the SHA-256 or build from
source.

---

## 🧪 Offline AI Studio (Mac Only — recommended)

A **Mac Studio with 512 GB or more** runs all listed models on one device:
**DeepSeek-R1 8B & DeepSeek-Coder 6.7B (lite tier)**, Qwen3-Coder-30B, HIDra-30B,
LOREA-30B (MLX), Qwen2.5-VL 7B, and the Wan 2.2 video model — $0 cloud, fully
offline. **The 552B/816B flagship models need more:** DeepSeek 4.1 Flash (552B,
IQ1_M) needs **288 GB+**; Muse Spark Open (816B) needs **512 GB+** for 4-bit (**2-bit fits 256 GB**). A **256 GB Mac
Studio** runs the 30B models and the lite stack, but **not** the flagship. Mac
only; Oracle and NVIDIA are excluded.

Full guide: [`offline-ai-studio/MAC-OFFLINE-SETUP.md`](./offline-ai-studio/MAC-OFFLINE-SETUP.md) · Scripts: `offline-ai-studio/scripts/mac-studio-setup.sh`

---

## 🎯 Choose your path

| | Path A — Free forever | Path B — High-end local | Path C — Real model, no hardware |
|---|---|---|---|
| **Model** | `deepseek-r1:8b` / `deepseek-coder:6.7b-instruct` | `DeepSeek-V4.1-Flash` IQ1_M/Q4 | `DeepSeek-V4.1-Flash` via API |
| **Hardware** | 8 GB RAM, any VPS, Oracle Free | 288 GB+ RAM/VRAM | any phone/laptop |
| **Cost** | $0 | hardware only | per-token (cheap) |
| **Setup** | `./scripts/setup.sh` | `./scripts/local-setup.sh --mode flagship --gpu` | `./scripts/setup.sh --mode api` |
| **Lifetime** | ✅ | ✅ | as long as you keep the key |

### Highlights
| | |
|---|---|
| ⚡ **Zero-setup start** — 1 copy-paste e Ollama + `deepseek-r1:8b` + Open WebUI ready. | 🌐 **Bengali-first guide** — সম্পূর্ণ বাংলা নির্দেশিকা (Word) included. |
| ☁️ **Oracle Always Free** — Ampere ARM 4 OCPU 24GB free for life, no billing. | 🐳 **Docker-only** — no host Ollama conflict, port 11434 safe. |
| 🔒 **Cloudflare Tunnel** — no IP change, no firewall port open, stable `https://` URL. | 💾 **Cloudflare R2 backup** — 10GB free, no re-pull needed after VM erase. |
| 🆓 **HF Spaces fallback** — free even without a card. | 🧠 **OpenAI-compatible API** — `http://localhost:11434/v1/chat/completions` + OpenCode ready. |
| 🧪 **Offline AI Studio** — HIDra-30B (uncensored) / LOREA-cyber-coder-30B (ethical) + Qwen2.5-VL + Wan 2.2 + Guaardvark (Mac Studio / NVIDIA). See `offline-ai-studio/README.md`. | |

---

## ⚡ Quick start

### Path A — Free forever (recommended for everyone)

On any Ubuntu 22.04/24.04 VM (Oracle Always Free, Hostinger, Contabo, Hetzner,
DigitalOcean…) or Linux home server:

```bash
git clone https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free.git
cd DeepSeek-v4-1-Flash-Free
chmod +x scripts/*.sh
./scripts/setup.sh
```

The installer:

1. installs Docker Engine if missing (Linux),
2. starts Ollama + Open WebUI,
3. pulls `deepseek-r1:8b`,
4. generates a stable `WEBUI_SECRET_KEY`,
5. waits for both health checks,
6. prints the URLs.

Open **http://YOUR_VM_IP:3000**, register the admin account immediately, pick
`deepseek-r1:8b`, chat.

> On a 4 GB machine: `./scripts/setup.sh --mode nano` (1.5B, ~1.1 GB).

### Path B — High-end local PC / workstation

Windows (Docker Desktop + WSL2):

```powershell
git clone https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free.git
cd DeepSeek-v4-1-Flash-Free
.\scripts\local-setup.ps1              # lite model, local tuning
.\scripts\local-setup.ps1 -Gpu         # + NVIDIA GPU reservation
.\scripts\local-setup.ps1 -Mode flagship -Gpu   # real V4.1-Flash, 288 GB+
```

Linux / macOS:

```bash
chmod +x scripts/*.sh
./scripts/local-setup.sh               # lite model, local tuning
./scripts/local-setup.sh --gpu         # + NVIDIA GPU
./scripts/local-setup.sh --mode flagship --gpu  # real V4.1-Flash, 288 GB+
```

**Flagship hardware reality check**

| Setup | Fits |
|---|---|
| Mac Studio M3 Ultra 512 GB | IQ1_M / Q4 |
| Mac Studio M5 Ultra 512 GB | IQ1_M / Q4 |
| Mac Studio M5 Ultra 256 GB | ❌ flagship; use 30B models or API |
| Threadripper + 256 GB DDR5 + 2× RTX 6000 Ada | IQ1_M |
| 4× H100 80 GB (320 GB) | IQ1_M |
| 6× H100 80 GB (480 GB) | Q4 |
| Gaming laptop 16–24 GB VRAM | ❌ use lite or API |
| Oracle Always Free 24 GB | ❌ use lite |

**30B-class models (resident, no SSD offload)**

| Model | Download | Min RAM/VRAM |
|---|---|---|
| Qwen3-Coder-30B | ~18 GB | 16–32 GB |
| HIDra-30B GGUF | ~18 GB | 16–32 GB |
| LOREA-30B (MLX) | ~18 GB | 16–32 GB (Apple Silicon only) |

On macOS, use the **native Ollama app** for Metal acceleration; Docker on macOS
has no GPU passthrough.

Local mode binds Open WebUI to `127.0.0.1` (this machine only). Set
`WEBUI_BIND=0.0.0.0` in `.env` if you want other devices on your LAN to connect.

The default flagship tag is the community IQ1_M build
`frob/deepseek-v4.1-flash:552b-a8b-1017-ud-iq1_M` (~259 GB). For the official
Unsloth GGUF at Q4 (~501 GB):

```bash
./scripts/setup.sh --mode flagship --local --gpu \
  --model hf.co/unsloth/DeepSeek-V4.1-Flash-1017-GGUF:UD-Q4_K_XL
```

### Path C — Real V4.1-Flash on any device (API)

```bash
cp .env.example .env
# edit .env:
#   ENABLE_OPENAI_API=true
#   OPENAI_API_BASE_URL=https://ollama.com/v1
#   OPENAI_API_KEY=your_key
./scripts/setup.sh --mode api
```

Works with any OpenAI-compatible endpoint: Ollama Cloud, DeepSeek API,
OpenRouter, LiteLLM, vLLM. This is the only way to use the 552B model without
288 GB of hardware.

### More free API capacity (optional)

[Free-LLM Router](./docs/FREE-LLM-ROUTER.md) is a third-party local router that
stacks many free provider tiers behind one address
(`http://localhost:4000/v1`, model `auto`). No account; keys are optional and
stay on your machine.

```powershell
irm https://free-llm.com/install.ps1 | iex   # Windows; macOS/Linux: curl -fsSL https://free-llm.com/install.sh | sh
```

---

## 🧩 Services

| Service | Default bind | URL | Auth |
|---|---|---|---|
| Open WebUI | `0.0.0.0:3000` | `http://localhost:3000` | ✅ accounts |
| Ollama API | `127.0.0.1:11434` | `http://127.0.0.1:11434/v1` | ❌ **never expose** |
| Cloudflare Tunnel | — | `https://ai.yourdomain.com` | Cloudflare Access |
| Cloudflare R2 | — | `r2:deepseek-backup` | private bucket |

Change ports in `.env` (`WEBUI_PORT`, `OLLAMA_PORT`). Keep `OLLAMA_BIND=127.0.0.1`.

---

## 🆓 Free · No subscription · No login required

**The lite stack** needs no account, no subscription, and no login. Optional cloud pieces (Oracle, Cloudflare, HuggingFace) are also free at entry level. The flagship local model needs hardware only — no subscription. **A public hostname protected by Cloudflare Access requires login by design.**

## 🆓 Cost & limits

| Component | Cost | Notes |
|---|---|---|
| Oracle Cloud Always Free | $0 lifetime | Ampere 4 OCPU / 24 GB RAM; runs the 8B model |
| Ollama + Open WebUI | $0 | open source |
| Cloudflare Tunnel | $0 | stable public URL, no open ports |
| Cloudflare R2 | $0 for 10 GB | **cannot** hold the 259–501 GB flagship model |
| Flagship local | hardware only | 288 GB+ RAM/VRAM |

> **R2 warning:** 10 GB is enough for the lite/coder models and WebUI data.
> Back up the flagship model to an external disk/NAS instead
> (`./scripts/offline-download.sh`).

---

## 🔐 Cloudflare Tunnel — public URL

Quick tunnel (test, URL changes on restart):

```bash
cloudflared tunnel --url http://localhost:3000
```

Permanent (Zero Trust dashboard):

1. Cloudflare Dashboard → **Zero Trust → Networks → Tunnels → Create tunnel**
2. Name: `deepseek-tunnel` → copy the **token**
3. On the VM:

```bash
sudo cloudflared service install YOUR_TUNNEL_TOKEN
sudo systemctl enable --now cloudflared
```

4. Public Hostname: `ai.yourdomain.com` → `http://localhost:3000`

Locally-managed tunnel config: `configs/tunnel-ready.yml`.
Do **not** create a public hostname for port 11434.

---

## 💾 Backup & restore (R2)

```bash
# one-time: configure rclone
rclone config create r2 s3 provider=Cloudflare \
  access_key_id=... secret_access_key=... \
  endpoint=https://YOUR_ACCOUNT_ID.r2.cloudflarestorage.com acl=private

./scripts/backup-r2.sh --dry-run   # preview
./scripts/backup-r2.sh             # WebUI data only; models excluded by default
./scripts/backup-r2.sh --include-models   # opt in (lite/coder models only)
./scripts/restore-r2.sh --yes      # uses copy, never wipes local data
```

The backup stops the containers first so SQLite and the model store are
consistent. `restore-r2.sh` uses `rclone copy` (not `sync`), so an empty or
wrong remote cannot delete your files. Restore stops the containers; start them
again with `docker compose up -d` when it finishes.

Config reference: `configs/rclone-r2.conf.example`.

---

## 📴 Offline bundle (USB / no internet)

```bash
./scripts/offline-download.sh deepseek-r1:8b ./offline-models
# → offline-models/ollama-models-deepseek-r1_8b-YYYY-MM-DD.tar.gz
```

Restore anywhere:

```bash
tar -xzf ollama-models-*.tar.gz
docker compose up -d
```

The archive is a clean copy taken with the containers stopped. For the flagship
model the archive is 259–501 GB, so use a real external drive.

---

## 🧪 Google Colab — demo only

Colab free is **not** lifetime hosting: ~12 h max, idle disconnect, VM wiped.
The free T4 (16 GB) cannot load V4.1-Flash. The notebook runs `deepseek-r1:8b`.

Notebook: `colab/colab-setup.ipynb` · Guide: `colab/README.md`. **The notebook runs `deepseek-r1:8b` (8B), not the 552B V4.1-Flash model.**

---

## 🖥️ Any VPS / home server

```bash
git clone https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free.git
cd DeepSeek-v4-1-Flash-Free
chmod +x scripts/*.sh
./scripts/vps-setup.sh
```

`vps-setup.sh` opens only SSH + the WebUI port in UFW. It deliberately does
**not** open 11434. For a home PC, use `./scripts/local-setup.sh`.

Nginx reverse proxy: `configs/nginx.conf.example` (WebUI only, WebSocket-ready).

---

## 🤖 API & OpenCode

```bash
curl http://127.0.0.1:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-r1:8b","messages":[{"role":"user","content":"Hi"}]}'
```

OpenCode (local):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "providers": {
    "ollama": { "settings": { "baseURL": "http://127.0.0.1:11434/v1" } }
  },
  "model": "ollama/deepseek-r1:8b"
}
```

OpenCode (Ollama Cloud / remote): `configs/opencode-cloud.json.example`.

Official links:

- https://www.deepseek.com/en/news/deepseek-v4-1-flash/
- https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash
- https://ollama.com/library/deepseek-v4.1-flash
- https://ollama.com/library/deepseek-r1
- https://recipes.vllm.ai/deepseek-ai/DeepSeek-V4.1-Flash

---

## 💻 DeepSeek-Coder

```bash
./scripts/coder-setup.sh
# or: ./scripts/setup.sh --mode coder
```

Model: `deepseek-coder:6.7b-instruct` (~3.8 GB). Details:
`configs/deepseek-coder.md`.

---

## 🧱 Project structure

```text
DeepSeek-v4-1-Flash-Free/
├─ docker-compose.yml            # Ollama + Open WebUI (safe defaults)
├─ docker-compose.local.yml      # local high-end PC tuning
├─ docker-compose.gpu.yml        # NVIDIA GPU reservation
├─ .env.example                  # every option, documented
├─ install.sh / install.ps1      # thin one-command wrappers
├─ PRODUCT.md / DESIGN.md        # stack-console product truth + design tokens
├─ dashboard/                    # static Stack Console (no build step)
│  ├─ index.html · assets/app.css · assets/app.js
│  ├─ assets/fonts/              # self-hosted woff2
│  └─ stack.json                 # written by scripts/stack-status.sh
├─ desktop/                      # Tanzir AI Studio (Windows desktop app)
│  ├─ app.py                     # entry point (window / --serve / --browser)
│  ├─ studio/                    # machine facts, repo inspect, download jobs, skills, chat, server
│  ├─ ui/                        # window UI (Chrome Aurora tokens)
│  ├─ tests/                     # offline unit tests (stub model server)
│  ├─ assets/studio.ico          # generated icon
│  ├─ studio.spec                # PyInstaller recipe
│  └─ README.md                  # run, build, states, security
├─ site/                         # landing page + download button (static)
│  ├─ index.html · assets/site.css · assets/site.js
│  ├─ assets/fonts/              # self-hosted woff2
│  ├─ downloads/                 # Tanzir-AI-Studio.exe at deploy time (git-ignored)
│  └─ _headers                   # attachment headers for the .exe
├─ wrangler.jsonc                # Cloudflare Workers static-assets config for site/
├─ scripts/build-site.ps1        # copies the built .exe into site/downloads
├─ configs/
│  ├─ opencode.json.example      # OpenCode local
│  ├─ opencode-cloud.json.example
│  ├─ openwebui.env.example      # env-var reference
│  ├─ nginx.conf.example         # WebUI only, no Ollama proxy
│  ├─ tunnel-ready.yml
│  ├─ rclone-r2.conf.example
│  ├─ r2-ready.env.example
│  └─ deepseek-coder.md
├─ cloudflare/                   # tunnel guide + config example
├─ colab/                        # demo notebook (8B only)
├─ docs/
│  ├─ SETUP-FLASH.md
│  ├─ SETUP-CODER.md
│  ├─ SETUP-BANGLA.md
│  ├─ FINAL-HARDWARE-MODEL-LIST.md
│  ├─ HARDWARE-SOFTWARE.md
│  ├─ SSD-OFFLOAD-RUNTIME.md
│  ├─ UNSLOTH-VS-GUAARDVARK.md
│  ├─ GUAARDVARK-OPTIONAL.md
│  ├─ FREE-LLM-ROUTER.md
│  ├─ IMPECCABLE-SKILL.md
│  └─ CLUSTER-GUIDE.md (in multi-agent/)
├─ agent-automation/            # AgenticSeek + n8n + Ollama offline automation
│  ├─ README.md
│  ├─ UNIFIED-OFFLINE-STACK.md
│  ├─ config.ini.example
│  └─ scripts/agenticseek-setup.sh + n8n-setup.sh + start-cyber-models.sh
├─ multi-agent/                  # council architecture + router + MCP config
│  ├─ README.md
│  ├─ CLUSTER-GUIDE.md
│  ├─ router.py
│  └─ router-config.json
├─ offline-ai-studio/            # Mac-only offline studio
│  ├─ README.md
│  ├─ MAC-OFFLINE-SETUP.md
│  └─ scripts/mac-studio-setup.sh
├─ scripts/
│  ├─ common.sh                  # shared helpers
│  ├─ setup.sh / setup.ps1       # universal installer
│  ├─ local-setup.sh / .ps1      # local high-end PC
│  ├─ vps-setup.sh               # firewall + installer
│  ├─ coder-setup.sh
│  ├─ qwen3-coder-setup.sh
│  ├─ infer-ssd-setup.sh / .ps1  # SSD-offload runtime
│  ├─ doctor.sh / doctor.ps1     # read-only diagnostics
│  ├─ quick-test.sh              # end-to-end smoke test
│  ├─ backup-r2.sh / restore-r2.sh
│  ├─ offline-download.sh
│  ├─ verify-docs.sh             # documentation checks
│  └─ push.sh                    # helper: pushes this repo to GitHub origin
├─ .github/workflows/
│  └─ verify-docs.yml            # CI: runs scripts/verify-docs.sh
├─ CHANGELOG.md
└─ README.md
```

---

## 🔐 Security & privacy

- **Never expose port 11434.** Ollama has no authentication. The default bind is
  `127.0.0.1`; keep it.
- Open WebUI: create the admin account on first visit; set
  `DEFAULT_USER_ROLE=pending` (default) so new accounts need approval.
- Use Cloudflare Access in front of the public hostname for real privacy.
- R2 bucket stays **private**; never share object URLs.
- Set an OCI billing cap of $0 if you use Oracle.
- `.env` is git-ignored. Never commit API keys or `WEBUI_SECRET_KEY`.

---

## 🐞 Troubleshooting

| Symptom | Fix |
|---|---|
| `permission denied` on Docker | `sudo usermod -aG docker $USER`, log out/in. Scripts fall back to `sudo`. |
| `port 11434 already in use` | Stop host Ollama: `sudo systemctl stop ollama` (the stack uses Docker). |
| Model not in WebUI | `docker exec deepseek-ollama ollama list` then pull it: `docker exec deepseek-ollama ollama pull deepseek-r1:8b` |
| WebUI keeps logging out | `WEBUI_SECRET_KEY` is empty. Run `./scripts/setup.sh` again or set it in `.env`. |
| WebUI not healthy | `docker compose logs --tail 100 open-webui` |
| Ollama OOM on flagship | You do not have 288 GB. Use `--mode lite` or `--mode api`. |
| Tunnel 404 | Hostname must point to `http://localhost:3000`, not 11434. |
| R2 backup fails | Check `rclone lsd r2:deepseek-backup` and that the token has Object Read & Write. |
| Colab pull fails | Colab cannot run V4.1-Flash. Use `deepseek-r1:8b`. |
| Everything weird | `./scripts/doctor.sh` |

---

## 🗓️ Changelog

<details open>
<summary><b>v1.1.2 — current</b></summary>

**Documentation & automation**
- Added architectural pitfalls: Nod tool-call + 64K context, AgenticSeek Docker `host.docker.internal`, HIDra/LOREA separate endpoints, Nod sleep/single-owner limit.
- Added Unsloth 1017 Engram SSD-offload memory path (128–145 GB RAM) alongside legacy 288 GB full-weight build.
- Added `agent-automation/UNIFIED-OFFLINE-STACK.md` + endpoint starter scripts.
- Added inline SVG banner in README (no external image dependency).

</details>

<details>
<summary><b>v1.1.1</b></summary>

- Corrected `multi-agent` 128GB claim; removed invalid `ollama pull deepseek-v4.1-flash`.
- Clarified 3-Mac role cluster vs Apple 4-Mac tensor cluster; added Apple MLX source link.
- Added `mac-512gb` router profile; aligned 256GB wording.
- Added `CHANGELOG.md`, `scripts/verify-docs.sh`, GitHub Actions CI check.

</details>

<details>
<summary><b>v1.1.0</b></summary>

**Correctness fixes**

- Removed the false "24 GB runs V4.1-Flash" claim. Documented real sizes
  (IQ1_M 259 GB, Q4 414 GB).
- `ollama pull deepseek-v4.1-flash` no longer used: Ollama only ships `:cloud`
  tags for it. Free tier now pulls `deepseek-r1:8b`; flagship uses IQ1_M/Q4.
- Fixed the R2 10 GB claim: it cannot hold the flagship model.
- Colab notebook no longer pulls a non-existent model or leaks a background
  process; runs an 8B model that fits a T4.

**Security fixes**

- Ollama is bound to `127.0.0.1` by default.
- `vps-setup.sh` no longer opens 11434 to the internet.
- Nginx no longer proxies the unauthenticated Ollama API.
- `DEFAULT_USER_ROLE=pending` so signups need admin approval.
- `WEBUI_SECRET_KEY` is generated and persisted.
- Local mode binds Open WebUI to `127.0.0.1` by default (LAN is opt-in).

**Reliability fixes**

- Health checks use `ollama list` and the WebUI `/health` endpoint.
- `.env` is actually wired into compose (ports, model, secret, API endpoint).
- `sg docker` removed; falls back to `sudo` correctly.
- `set -Eeuo pipefail` everywhere; no more silent failures.
- Backup stops containers for a consistent copy; restore uses `copy`, not
  `sync`, and never touches host paths.
- Offline script produces a real restorable archive.
- `quick-test.sh` and `doctor.sh` added.
- OpenCode config updated to the current `providers.settings` schema.
- Cloudflare config files use a valid `tunnel` UUID + `credentials-file`.
- Compose GPU/local overlays added; CRLF and `.gitignore` cleaned up.

</details>

<details>
<summary><b>v1.0.1</b></summary>

- Host vs container Ollama port conflict, restore guard, `sg docker`,
  arch-detect, CRLF fix.

</details>

<details>
<summary><b>v1.0.0</b></summary>

- Initial public release.

</details>

---

## 💖 Support the developer

<div align="center">

[![Support on SupportKori](https://img.shields.io/badge/💖_SUPPORT_THE_DEVELOPER-SupportKori-FFDD00?style=for-the-badge&labelColor=111827)](https://www.supportkori.com/tanzirahmed)

**DeepSeek Free by Tanzir Ahmed** · *Zero Investment • Lifetime Use*

</div>

---

## 🙏 Development credit & legal notice

- **Model:** © DeepSeek / @deepseek-ai — [`DeepSeek-V4.1-Flash`](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) · [News](https://www.deepseek.com/en/news/deepseek-v4-1-flash/) · [Ollama](https://ollama.com/library/deepseek-v4.1-flash). Weights are **not** included or redistributed by this repo.
- **This repo (scripts/docs):** © Tanzir Ahmed — MIT (see `LICENSE`, `NOTICE.md`).
- **Others:** Ollama, Open WebUI, Cloudflare, Oracle — their own licenses/trademarks.
- **Copyright / ICT law:** downloads happen from official sources; no copied
  source, logo, or paywall bypass. Details: [`NOTICE.md`](./NOTICE.md).

---

## 📄 License

**MIT** — free to use, modify, and distribute.

<div align="center">

© 2026 Tanzir Ahmed — **DeepSeek Free**

[Repository](https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free) · [Issues](https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free/issues) · [Support](https://www.supportkori.com/tanzirahmed)

</div>
