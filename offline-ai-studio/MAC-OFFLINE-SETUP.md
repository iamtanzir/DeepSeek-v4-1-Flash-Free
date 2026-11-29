# Offline AI Studio — Mac Only (Full Setup)

**Mac Studio (Apple Silicon) runs the 30B-class models on one device** — DeepSeek-R1 8B, DeepSeek-Coder 6.7B (lite), Qwen3-Coder-30B, HIDra-30B, LOREA-30B (MLX), Qwen2.5-VL 7B, Wan 2.2 — $0 cloud, fully offline. Flagship DeepSeek 4.1 Flash (552B) and Muse Spark (816B) need 512 GB+ or a cluster/SSD path.

## Verified hardware (Apple, 25 Aug 2026)
- **Mac mini M6** — 12-core CPU, 12-core GPU, Dual 16-core Neural Engine, up to 32GB unified, 170GB/s → profile `mac-32gb`
- **Mac Studio M5 Ultra** — quad-die, 36-core CPU, 80-core GPU, up to 512GB unified, 1.2TB/s → profile `mac-256gb`
- Source: https://www.apple.com/newsroom/2026/08/apple-introduces-m6-and-m5-ultra-for-a-big-leap-in-performance-and-ai-compute/
- Cluster: 4x M5 Ultra, 816B model at 36.73 tok/s (Apple ML Research, 15 Oct 2026)

## Hardware (minimum)
- **Mac Studio M5 Ultra** — 128 GB recommended / 256 GB+ best (up to 512 GB). Mac mini M6 supports up to 32 GB and is limited to the `mac-32gb` profile.
- **Storage:** 1 TB+ NVMe SSD (models ~100 GB+)
- **OS:** macOS Sequoia 15+ (MLX + Metal)

## Software
- **Ollama** (native Metal app) — `brew install ollama`
- **MLX** (Apple Silicon) — `pip install mlx mlx-lm`
- **Guaardvark** (self-hosted AI studio) — orchestrates coding + vision + video + cybersec
- **HuggingFace CLI (hf)** — model download
- **Python 3.11+** — Guaardvark runtime
- **Docker Desktop** (optional, for Open WebUI) — `brew install --cask docker`

## AI Models (Mac-only, all verified)
| Model | Format | RAM needed | Use case |
|---|---|---|---|
| DeepSeek 4.1 Flash | Ollama (Metal) | 8 GB+ | General chat (Bangla/English) |
| DeepSeek Coder 6.7b | Ollama (Metal) | 8 GB | Code (small) |
| DeepSeek Coder 33b | Ollama (Metal) | 24 GB+ | Code (large) |
| Qwen3-Coder-30B-A3B | Ollama / MLX | 24 GB+ (Q4) | Code-focused, agentic |
| HIDra-30B-A3B | GGUF (llama.cpp/Ollama) | 24 GB+ | Uncensored payload gen (XSS/SQLi/SSRF/CmdInj) |
| LOREA-cyber-coder-30B | MLX (Apple Silicon) | 32 GB+ unified | Ethical cyber coder (rejects unauthorized attacks) |
| Qwen2.5-VL | Ollama / MLX | 8 GB+ | Vision (screen/UI/image) |
| Wan 2.2 (TI2V-5B) | Diffusers (Metal) | 24 GB+ | Text/Image-to-Video |

## Full Setup (copy-paste, Mac Terminal)

```bash
# 1. Homebrew + Ollama + MLX
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install ollama python@3.11
pip install mlx mlx-lm huggingface_hub

# 2. Vision model
ollama pull qwen2.5-vl:7b

# 3. Lite DeepSeek models (Ollama)
ollama pull deepseek-r1:8b
ollama pull deepseek-coder:6.7b-instruct
# optional (large): ollama pull deepseek-coder:33b
# NOTE: deepseek-v4.1-flash (552B) is NOT on Ollama as a local tag.
# Use the GGUF/SSD-offload path below (scripts/infer-ssd-setup.sh), a 512GB+
# Mac Studio, or API mode. See docs/SSD-OFFLOAD-RUNTIME.md.

# 4. Qwen3-Coder
ollama pull qwen3-coder:30b-a3b-instruct   # if available; else download HF GGUF

# 5. HIDra (GGUF) — download from HF
hf download SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec --local-dir ~/models/hidra

# 6. LOREA (MLX) — download from HF
hf download Soaperloafidksum/LOREA-cyber-coder-30B-A3B-v5.1 --local-dir ~/models/lorea

# 7. Wan 2.2 (video) — pip install diffusers
pip install diffusers transformers accelerate

# 8. Guaardvark (self-hosted AI studio) — verify official repo first
# git clone <official guaardvark repo> && cd guaardvark && pip install -r requirements.txt && python main.py

# 9. Open WebUI (optional Docker)
docker run -d -p 3000:8080 --add-host=host.docker.internal:host-gateway --name open-webui --restart unless-stopped ghcr.io/open-webui/open-webui:main
```

## Capability Router (Auto Model Selection)

Use the router to pick the right model for the task and device memory:
`python multi-agent/router.py --profile mac-12gb --task code`
Profiles: `mac-12gb`, `mac-32gb`, `mac-256gb`, `mac-cluster-3`, `nvidia-24gb`, `oracle-24gb`.
See [`multi-agent/README.md`](../multi-agent/README.md) for the full capability table.

## Quick test
```bash
ollama list
curl http://localhost:11434/v1/chat/completions -H "Content-Type: application/json" -d '{"model":"deepseek-v4.1-flash","messages":[{"role":"user","content":"Hi"}]}'
```

## Credits & Legal
- DeepSeek 4.1 Flash / Coder © DeepSeek (@deepseek-ai)
- Qwen3-Coder-30B © Qwen (Alibaba)
- HIDra-30B-A3B © SAPSAN-SKLEP
- LOREA-cyber-coder-30B © Soaperloafidksum
- Qwen2.5-VL © Qwen team
- Wan 2.2 © Wan team
- Guaardvark © respective owner
- Ollama, Open WebUI, Docker, HuggingFace — respective licenses
- Setup scripts/docs © Tanzir Ahmed — MIT (LICENSE)
- **Use only authorized environments** — unauthorized attack = ICT Act 2006 / Cyber Security Act 2023 / DMCA
- Report infringement: GitHub Issues
