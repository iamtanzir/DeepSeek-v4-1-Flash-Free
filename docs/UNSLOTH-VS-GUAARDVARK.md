# Unsloth vs Guaardvark — Which One for This Project?

Verified 30 Nov 2026 from:
- Unsloth docs: https://unsloth.ai/docs
- Guaardvark repo: https://github.com/guaardvark/guaardvark

## Short answer

**They are not rivals.** Unsloth = model download/run/train layer. Guaardvark = full self-hosted studio/orchestration layer. For this repo:

- Need to **download, quantize, run, or fine-tune** DeepSeek/Qwen models → **Unsloth**.
- Need **one UI for chat + files/RAG + screen agents + coding swarms + video/image/music/voice + MCP** → **Guaardvark**.
- Already have Ollama + Open WebUI + AgenticSeek + n8n/Nod → add Unsloth first; add Guaardvark only if you want the all-in-one studio.

## What Unsloth gives you

- Native app for macOS / Linux / Windows; NVIDIA, AMD, Intel and CPU setups.
- Install: `curl -fsSL https://unsloth.ai/install.sh | sh`
- Runs and trains 500+ models, including DeepSeek-V4.1-Flash and Qwen3.8.
- GGUF / Dynamic 3.1 / Engram downloads with memory guidance.
- `unsloth start` connects local models to agents:
  - `unsloth start claude`
  - `unsloth start codex`
  - `unsloth start opencode`
  - plus DeepSeek Harness, VS Code, Hermes Agent, OpenClaw.
- Built-in browser/RAG, tool calling, sandboxing, OpenAI-compatible API, LAN/Cloudflare HTTPS.

## What Guaardvark gives you

- Self-hosted AI studio, MIT licensed.
- Quick start (Linux + NVIDIA): `curl -fsSL https://guaardvark.com/install.sh | bash` → `http://localhost:5173`.
- Also supports Docker, Windows 11 via WSL2, macOS on Apple Silicon, and a PyPI CLI.
- Chat with your files (RAG), plan mode, screen/browser agents, parallel coding agents in git worktrees.
- MCP server for Claude Code, Cursor, Codex, Gemini CLI, Zed and more; also an MCP client.
- Video (Wan 2.2, LTX, HunyuanVideo, CogVideoX, PAN 2, MiniMax H3), image, music, voice, LoRA training.
- One GPU orchestrator: jobs share VRAM instead of fighting; README says one 16 GB NVIDIA card runs the whole studio (larger MiniMax H3 builds need 24/48 GB).

## Decision table

| Need | Best pick |
|---|---|
| Pull/download GGUF with correct quant | Unsloth / Ollama |
| Run flagship V4.1-Flash with Engram SSD offload | Unsloth |
| Fine-tune / LoRA / export GGUF | Unsloth |
| Connect local model to Claude Code / Codex / OpenCode | Unsloth `unsloth start ...` |
| One desktop for RAG + agents + video/image/music | Guaardvark |
| Screen agent with its own desktop/browser | Guaardvark |
| Parallel coding agents / swarms | Guaardvark |
| Workflow triggers + app glue | n8n / Nod (already in this repo) |

## Recommended stack for this repo

```text
Ollama :11434        lite models (deepseek-r1:8b, coder, vision)
Unsloth              flagship GGUF download/run + unsloth start for agents
HIDra/LOREA          separate endpoints :8081 / :8080
AgenticSeek          autonomous agent
n8n / Nod            workflow + orchestration
Guaardvark (optional) all-in-one studio instead of assembling pieces yourself
```

## Honest caveats

- Guaardvark's documented quick start is Linux + NVIDIA GPU; Apple Silicon is supported but NVIDIA has the widest feature path.
- Unsloth is a model runtime/trainer; it is not a full desktop automation studio like Guaardvark.
- You do not need both to start. Start with Ollama + Unsloth, add Guaardvark if you want the studio.
- Model weights remain copyright of their publishers; fine-tuning/training must respect model licenses.

## Legal
Unsloth © Unsloth AI · Guaardvark © Guaardvark contributors (MIT). Setup notes © Tanzir Ahmed — MIT.
Use only in authorized environments. ICT Act 2006 / Cyber Security Act 2023 / DMCA apply.
