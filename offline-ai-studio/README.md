# Offline AI Studio — Full Setup Guide (Mac)

Fully offline, budget-conscious setup: coding (with vision), video generation, and security automation (XSS, SQLi, payload) in one self-hosted AI studio.
No cloud API. No data leaves the machine.

## Verified Apple hardware (25 Aug 2026)

Source: https://www.apple.com/newsroom/2026/08/apple-introduces-m6-and-m5-ultra-for-a-big-leap-in-performance-and-ai-compute/

| Chip / Device | CPU | GPU | Memory | Bandwidth |
|---|---|---|---|---|
| Mac mini M6 (2 nm) | 12-core | 12-core + Neural Accelerators | up to 32GB unified | 170GB/s |
| Mac Studio M5 Ultra (quad-die) | up to 36-core | up to 80-core + Neural Accelerators | up to 512GB unified | 1.2TB/s |

Cluster reference: Apple ML Research (15 Oct 2026) demonstrated 4x M5 Ultra Mac Studios in tensor parallel running an 816B model at 36.73 tokens/s. Source: https://machinelearning.apple.com/research/mlx-distributed-inference. For one large model Apple's reference is 4 Macs; this repo also uses a separate 3-Mac role cluster for independent tasks. Do not treat these as the same setup.

### Cluster profiles (aligned)

| Profile | Cluster | Use |
|---|---|---|
| `mac-cluster-3` | 3 Macs (12+32+256 GB) | role-based dispatch: code / vision+payload / video |
| Apple reference | 4× M5 Ultra | one 816B model, 36.73 tok/s (tensor parallel) |
Source: https://machinelearning.apple.com/research/mlx-distributed-inference

## Device profiles used by this project

| Profile | Hardware class | Role |
|---|---|---|
| `mac-12gb` | Mac 12GB | DeepSeek Coder 6.7B only |
| `mac-32gb` | Mac mini M6 32GB class | Qwen2.5-VL (vision), HIDra-30B (payload), Wan 2.2 video — sequential load |
| `mac-256gb` | Mac Studio M5 Ultra 256GB config | 30B-class + lite stack + video; **DeepSeek 4.1 Flash (552B) & Muse Spark (816B) need 512GB+ / cluster / SSD-offload** |
| `mac-cluster-3` | 3-Mac role cluster | code node + vision/payload node + video node |

Cluster command example:
```bash
python multi-agent/router.py --profile mac-cluster-3 --task code
python multi-agent/router.py --profile mac-cluster-3 --task payload
python multi-agent/router.py --profile mac-cluster-3 --task video
```

## AI models

| Model | Format | Use |
|---|---|---|
| DeepSeek 4.1 Flash | Ollama / Metal | general chat, Bangla/English reasoning |
| DeepSeek Coder 6.7B / 33B | Ollama / Metal | code generation and debug |
| Qwen3-Coder-30B | Ollama / MLX | agentic coding |
| HIDra-30B (GGUF) | llama.cpp / Ollama | uncensored red-team payload generation |
| LOREA-cyber-coder-30B | MLX (Apple Silicon) | ethical cyber coding, rejects unauthorized attacks |
| Qwen2.5-VL | Ollama / MLX | vision, screen and image analysis |
| Wan 2.2 (TI2V-5B) | Diffusers / Metal | local video generation |
| Guaardvark | self-hosted studio | orchestrates coding + vision + video + cybersec, MCP to Claude Code / Cursor / Gemini CLI |

## Setup (copy-paste)

Mac:
```bash
chmod +x offline-ai-studio/scripts/mac-studio-setup.sh
./offline-ai-studio/scripts/mac-studio-setup.sh
```

Full step-by-step Mac guide: [`MAC-OFFLINE-SETUP.md`](./MAC-OFFLINE-SETUP.md)

## Model download (official sources)
- DeepSeek 4.1 Flash: https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash
- DeepSeek Coder: https://ollama.com/library/deepseek-coder
- Qwen3-Coder: https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct
- HIDra: https://huggingface.co/SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec
- LOREA: https://huggingface.co/Soaperloafidksum/LOREA-cyber-coder-30B-A3B-v5.1
- Qwen2.5-VL: `ollama pull qwen2.5-vl:7b`
- Wan 2.2: https://huggingface.co/Wan-AI
- Guaardvark: verify the official repo before install

## Legal / ICT Law
- Use this setup only in authorized environments. Unauthorized attacks violate ICT Act 2006 / Cyber Security Act 2023 / DMCA.
- Model weights copyright © respective owners. This repo does not redistribute weights.
- HIDra is uncensored: use only on systems you own or have written permission to test.
- LOREA rejects unauthorized attacks by design.
- Report infringement: GitHub Issues.

## Credits
- DeepSeek © DeepSeek (deepseek-ai)
- Qwen3-Coder and Qwen2.5-VL © Qwen
- HIDra © SAPSAN-SKLEP
- LOREA © Soaperloafidksum
- Wan 2.2 © Wan team
- LTX 2.5 © LTX team
- Guaardvark © respective owner
- Setup scripts/docs © Tanzir Ahmed — MIT (see LICENSE)
