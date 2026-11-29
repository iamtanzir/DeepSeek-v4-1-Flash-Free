# Hardware & Software Requirements — DeepSeek v4.1 Flash & Coder

## 1. Hardware (minimum → recommended)

| Component | Path A (Free forever) | Path B (High-end local) | Path C (Cloud/API) | Offline AI Studio |
|---|---|---|---|---|
| **CPU** | 2 vCPU (Oracle Ampere ARM) | Apple M5 Ultra (Mac Studio) / M6 (Mac mini) / x86_64 AVX2 | any | Mac Studio / RTX 4090/5090 |
| **RAM** | 8 GB+ (24 GB Oracle Free) | 128–256 GB unified | 4 GB (client only) | 128 GB+ / 24 GB VRAM |
| **Storage** | 40 GB free (model 4–8 GB) | 500 GB+ NVMe SSD | 2 GB | 1 TB+ NVMe SSD |
| **GPU** | none (CPU) | Apple Metal / NVIDIA CUDA | none | Apple Metal / NVIDIA CUDA |
| **Network** | 10 Mbps+ (model pull once) | optional | always | optional (offline) |
| **OS** | Ubuntu 22.04/24.04 (ARM/x86) | macOS Sequoia+ | any | macOS / Ubuntu 22.04+ |

### Device examples
- **Laptop/Desktop:** Windows 10/11 (WSL2), macOS (Apple Silicon), Linux
- **VPS/Cloud:** Oracle Always Free (Ampere ARM), Hostinger, Contabo, Hetzner, DigitalOcean
- **Mac:** Mac Studio M5 Ultra (128/256/512 GB) or Mac mini M6 (up to 32 GB) — MLX-optimized
- **GPU PC:** RTX 4090/5090 (24 GB+ VRAM) — CUDA

## 2. Software (what you need)

### Core (all paths)
- **Docker** (Docker Desktop on Windows/Mac, `docker.io` on Linux) — runs Ollama + Open WebUI
- **Ollama** — model runtime (e.g. `ollama pull deepseek-r1:8b`; V4.1-Flash needs GGUF/SSD path)
- **Git** — clone repo
- **curl** — download installer
- **bash** (Linux/macOS) / **PowerShell** (Windows)

### Optional (client / GUI)
- **GPT4All** — desktop GUI, supports Ollama + local models (Windows/Mac/Linux)
- **LM Studio** — GUI for local GGUF models (Windows/Mac/Linux)
- **Ollama app** (Mac) — native Metal, no Docker needed
- **Open WebUI** (Docker) — ChatGPT-like web UI (included in repo)
- **VS Code + Continue extension** — code completion with local model
- **Cursor / Claude Code / Gemini CLI** — MCP integrate with Guaardvark

### Cloud / tunnel
- **Cloudflare Tunnel (cloudflared)** — free public URL
- **Cloudflare R2 + rclone** — 10 GB free backup
- **Oracle Cloud account** — Always Free VM

### Offline AI Studio (Mac/NVIDIA)
- **MLX** (Mac) / **CUDA 12.x** (NVIDIA)
- **Guaardvark** (self-hosted AI studio)
- **HuggingFace CLI (hf)** — model download
- **Python 3.11+** — Guaardvark runtime

## 3. AI Models (use case → model)

| Use case | Model | Where to get | RAM needed |
|---|---|---|---|
| General chat (Bangla/English) | `deepseek-v4.1-flash` | Ollama / HF | 8 GB+ |
| Code (small) | `deepseek-coder:6.7b-instruct` | Ollama / HF | 8 GB |
| Code (large, agentic) | `qwen3-coder:30b-a3b-instruct` | Ollama / HF | 24 GB+ |
| Vision (screen/UI) | `qwen2.5-vl:7b` | Ollama / HF | 8 GB |
| Uncensored payload (red-team) | HIDra-30B-A3B (GGUF) | HF (SAPSAN-SKLEP) | 24 GB+ |
| Ethical cyber coder | LOREA-cyber-coder-30B (MLX) | HF (Soaperloafidksum) | 32 GB+ (Mac) |
| Video gen | Wan 2.2 (5B) / LTX 2.5 | HF / diffusers | 24 GB+ unified memory or VRAM |

## 4. Quick decision
- **No GPU, budget VPS** → Path A (`deepseek-r1:8b` / `deepseek-coder:6.7b`)
- **Mac Studio 128GB** → Path B + LOREA MLX + Qwen2.5-VL + Wan 2.2
- **NVIDIA 24GB+ GPU** → HIDra GGUF + Wan 2.2 (CUDA)
- **Phone/laptop only** → Path C (API, per-token)

## 5. Verify (one command)
```bash
./scripts/doctor.sh   # Linux
# or
.\scripts\doctor.ps1 # Windows PowerShell
```

## 6. Credits & Legal
- Models © DeepSeek, Qwen, SAPSAN-SKLEP, Soaperloafidksum, Wan, LTX teams
- Ollama, Open WebUI, Docker, Cloudflare, GPT4All, LM Studio — respective licenses
- This repo © Tanzir Ahmed — MIT (LICENSE)
- Use only authorized environments — ICT Act 2006 / Cyber Security Act 2023 / DMCA
- Report infringement: GitHub Issues
