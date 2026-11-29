# Multi-Agent Setup — Sub-Agent Council (Guaardvark + MCP)

**All models run in parallel, best answer is picked, final feedback goes to the main chat box** — self-hosted AI studio.

## ⚠️ Important — Fully Offline + Offensive Capable

- **100% offline** — no cloud API, no data leaves your machine (Mac Studio / NVIDIA GPU)
- **Offensive capable** — HIDra-30B (uncensored) generates XSS, SQLi, SSRF, CmdInj, reverse shell, BadUSB/HID payload, script gen
- **Ethical boundary** — LOREA-30B rejects unauthorized attacks (respects authorization)
- **Use only authorized environments** — ICT Act 2006 / Cyber Security Act 2023 / DMCA
- Model weights copyright © respective owners (DeepSeek, Qwen, SAPSAN-SKLEP, Soaperloafidksum, Wan, LTX)

## Architecture

```
                         ┌─────────────────────────────┐
                         │   User (Main Chat Box)      │
                         └─────────────┬───────────────┘
                                       │ prompt
                                       ▼
                         ┌─────────────────────────────┐
                         │   Aggregator (Guaardvark)   │
                         │   - spawn sub-agents        │
                         │   - collect results         │
                         │   - pick best / merge       │
                         │   - final feedback          │
                         └──┬──┬──┬──┬──┬─────────────┘
                            │  │  │  │  │
        ┌───────────────────┘  │  │  │  └────────────────────┐
        │                      │  │  │                       │
        ▼                      ▼  ▼  ▼                       ▼
   ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────────┐
   │ HIDra   │ │ LOREA   │ │ Qwen3   │ │ DeepSeek│ │ Qwen2.5-VL  │
   │ 30B     │ │ 30B     │ │ Coder   │ │ 4.1     │ │ (vision)    │
   │ payload │ │ ethical │ │ code    │ │ reason  │ │ screen/UI   │
   └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └──────┬──────┘
        │            │            │            │              │
        └────────────┴────────────┴────────────┴──────────────┘
                               │
                               ▼
                   ┌─────────────────────┐
                   │  Wan 2.2 (video)    │  (optional, on-demand)
                   └─────────────────────┘
```

## Sub-agents (role)

| Sub-agent | Model | Role |
|---|---|---|
| `cyber-payload` | HIDra-30B (GGUF) | XSS/SQLi/SSRF/CmdInj payload, red-team |
| `cyber-ethical` | LOREA-30B (MLX) | code review, ethical boundary, reject unauthorized |
| `code-gen` | Qwen3-Coder-30B | code gen, debug, refactor |
| `reasoning` | DeepSeek 4.1 Flash | general reasoning, Bangla/English |
| `vision` | Qwen2.5-VL | screen/UI/image analysis |
| `video` | Wan 2.2 (on-demand) | text/image-to-video |

## Aggregator logic (best answer pick)

```
You are the aggregator. You received answers from N sub-agents.
Task: Pick the BEST answer. If conflict, explain why. Respect LOREA ethical rejection.
Final feedback in user's language (Bangla/English). Include: chosen answer + reason + rejected alternatives.
```

## Setup (Mac Studio 128GB+)

```bash
# 1. All models (Ollama + MLX + GGUF)
ollama pull deepseek-v4.1-flash
ollama pull deepseek-coder:6.7b-instruct
ollama pull qwen3-coder:30b-a3b-instruct
ollama pull qwen2.5-vl:7b
hf download SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec --local-dir ~/models/hidra
hf download Soaperloafidksum/LOREA-cyber-coder-30B-A3B-v5.1 --local-dir ~/models/lorea
pip install diffusers  # Wan 2.2

# 2. Guaardvark (self-hosted AI studio) — verify official repo
# git clone <official guaardvark> && cd guaardvark && pip install -r requirements.txt

# 3. MCP config (guaardvark/mcp_config.json)
```

```json
{
  "mcpServers": {
    "guaardvark": {
      "command": "python",
      "args": ["guaardvark/mcp_server.py"],
      "env": { "MODELS": "deepseek-v4.1-flash,deepseek-coder:6.7b,qwen3-coder:30b,hidra-30b,lorea-30b,qwen2.5-vl:7b" }
    }
  },
  "agents": {
    "main": { "model": "deepseek-v4.1-flash", "role": "aggregator" },
    "code": { "model": "qwen3-coder:30b", "role": "code-gen" },
    "cyber": { "model": "hidra-30b", "role": "payload" },
    "ethical": { "model": "lorea-30b", "role": "review" },
    "vision": { "model": "qwen2.5-vl:7b", "role": "screen" }
  }
}
```

## Mac Cluster (3 Macs) + Maximum Size

Verified guide: [`CLUSTER-GUIDE.md`](./CLUSTER-GUIDE.md). Apple confirmed 4-Mac tensor parallel cluster (36.73 tok/s on 816B model). For this repo, role-based dispatch across 12GB/32GB/256GB Macs is recommended; 2–4 Macs are practical for one large model.

## Device Profiles — capability-based routing

Use `router.py` to select the right model from the task and the device memory.
The router picks the first available model, falls back automatically, and keeps
work going even when one model is absent.

```bash
# Mac 12GB: code only
python multi-agent/router.py --profile mac-12gb --task code

# Mac 32GB: offensive model + video model (sequential load)
python multi-agent/router.py --profile mac-32gb --task payload
python multi-agent/router.py --profile mac-32gb --task video

# Mac Studio 256GB: all models, image input routed to vision model
python multi-agent/router.py --profile mac-256gb --task vision --image
```

| Profile | Device | Models available | Loading |
|---|---|---|---|
| `mac-12gb` | Mac 12GB | DeepSeek Coder 6.7B, Qwen2.5-VL | one model at a time |
| `mac-32gb` | Mac 32GB | HIDra-30B, Wan 2.2, Qwen2.5-VL, DeepSeek Coder 6.7B | sequential |
| `mac-256gb` | Mac Studio 256GB | all models | all resident or on-demand |

**Apple hardware verified (25 Aug 2026):**
- Mac mini M6: 2nm, 12-core CPU, 12-core GPU, Dual 16-core Neural Engine, **up to 32GB unified memory**, 170GB/s bandwidth. Source: https://www.apple.com/newsroom/2026/08/apple-introduces-m6-and-m5-ultra-for-a-big-leap-in-performance-and-ai-compute/
- Mac Studio M5 Ultra: quad-die, 36-core CPU, 80-core GPU, **up to 512GB unified memory**, 1.2TB/s bandwidth. Same source.
- Cluster reference: 4x M5 Ultra Mac Studio, 816B model at 36.73 tok/s (Apple ML research, 15 Oct 2026).
| `nvidia-24gb` | NVIDIA 24GB VRAM | all profile models except LOREA (MLX only) and flagship V4.1-Flash (288 GB+) | on-demand |
| `oracle-24gb` | Oracle 24GB | DeepSeek lite, Coder 6.7B, Qwen2.5-VL, HIDra (tight) | one model at a time |

Task routes: `vision` (image input), `code`, `payload`, `ethical_review`, `video`, `general`.
An image always routes to `qwen2.5-vl:7b` first. Model names are defined in
`router-config.json` and can be edited without changing code.

## Hardware
- **Mac Studio 128GB+** — all models load (DeepSeek + Qwen3-Coder + HIDra + LOREA + Qwen2.5-VL) ≈ 80-100 GB
- **NVIDIA 48GB+ VRAM** — same setup (LOREA requires MLX and is not supported)
- **Oracle 24GB** — cannot run all models at the same time (sequential load / swap)

## Credits & Legal
- Models © DeepSeek, Qwen, SAPSAN-SKLEP, Soaperloafidksum, Wan, LTX
- Guaardvark © respective owner (verify official repo)
- MCP © Anthropic
- Ollama, Open WebUI, Docker, HuggingFace — respective licenses
- Setup scripts/docs © Tanzir Ahmed — MIT (LICENSE)
- **Use only authorized environments** — ICT Act 2006 / Cyber Security Act 2023 / DMCA
- Report infringement: GitHub Issues
