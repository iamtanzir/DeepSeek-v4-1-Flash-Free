# Offline AI Studio — Full Setup Guide

**সম্পূর্ণ অফলাইন, বাজেট-বান্ধব** — কোডিং (ভিশনসহ), ভিডিও তৈরি, সাইবার অটোমেশন (XSS, SQLi, পেলোড) একসাথে।

## হার্ডওয়্যার
| | Mac Studio M5/M6 Ultra (128GB+) | NVIDIA GPU PC (RTX 4090/5090 24GB+) |
|---|---|---|
| OS | macOS Sequoia+ | Ubuntu 22.04/24.04 |
| RAM/VRAM | 128-256GB unified | 24GB+ VRAM |
| MLX | ✅ (LOREA MLX) | ❌ |
| CUDA | ❌ | ✅ |
| Best for | LOREA MLX + Qwen2.5-VL + Guaardvark | HIDra GGUF + Wan 2.2 + Guaardvark |

## AI মডেল (বাছাই)
| মডেল | ধরন | ব্যবহার |
|---|---|---|
| **HIDra-30B-A3B (GGUF)** | আনসেন্সর্ড, অফলাইন রেড-টিম | XSS, SQLi, SSRF, CmdInj, reverse shell, BadUSB/HID payload, script gen |
| **LOREA-cyber-coder-30B-A3B (MLX)** | Apple Silicon optimized, agentic | SQLi/CmdInj/IDOR/Path traversal analysis, authorization chara attack reject (ethical) |
| **Qwen2.5-VL** | Vision-language | screen agent, UI automation, image analysis |
| **Wan 2.2 (5B) / LTX 2.5** | Video gen | local GPU video generation |
| **Guaardvark** | Self-hosted AI studio | orchestrate coding + vision + video + cybersec, MCP integrate with Claude Code/Cursor/Gemini CLI |

## Setup (copy-paste)
### Mac Studio
```bash
chmod +x offline-ai-studio/scripts/mac-studio-setup.sh
./offline-ai-studio/scripts/mac-studio-setup.sh
```
### NVIDIA GPU PC
```bash
chmod +x offline-ai-studio/scripts/nvidia-gpu-setup.sh
./offline-ai-studio/scripts/nvidia-gpu-setup.sh
```

## Model download (official HF)
- HIDra: https://huggingface.co/SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec
- LOREA: https://huggingface.co/Soaperloafidksum/LOREA-cyber-coder-30B-A3B-v5.1
- Qwen2.5-VL: `ollama pull qwen2.5-vl:7b`
- Wan 2.2: pip install diffusers (official repo)
- Guaardvark: official self-hosted repo (verify before install)

## ⚠️ Legal / ICT Law
- এই setup **authorized environment**-এ ব্যবহার করো — unauthorized attack = ICT Act 2006 / Cyber Security Act 2023 + DMCA violation.
- Model weights copyright © respective owners (SAPSAN-SKLEP, Soaperloafidksum, Qwen, Wan, LTX). This repo does NOT redistribute weights.
- HIDra uncensored — only use on systems you own or have written permission for.
- LOREA ethical boundary — rejects unauthorized attacks by design.
- Report infringement: GitHub Issues.

## Credits
- HIDra-30B-A3B © SAPSAN-SKLEP
- LOREA-cyber-coder-30B-A3B © Soaperloafidksum
- Qwen2.5-VL © Qwen team
- Wan 2.2 © Wan team
- LTX 2.5 © LTX team
- Guaardvark © respective owner
- Setup scripts/docs © Tanzir Ahmed — MIT (see LICENSE)
