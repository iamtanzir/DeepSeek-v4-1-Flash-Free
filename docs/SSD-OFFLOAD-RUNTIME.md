# SSD-Offload Runtime (Low-Memory Flagship Path)

Reviewed 27 Nov 2026. Product/engine names are recorded for reference only; no external links are stored in this repository.

## Why this matters

The normal path in this repo needs 288 GB+ combined RAM/VRAM for DeepSeek-V4.1-Flash
IQ1_M (~259 GB) and ~512 GB for Q4 (500.7 GB). An SSD-offload engine takes a
different approach: it keeps only active expert weights in memory and streams the
rest from NVMe storage. This makes 800B-class models possible on much smaller
memory, at lower speed.

## Published engine figures (not benchmarked in this repo)

| Model | Parameters | Min memory | Recommended memory | Storage |
|---|---|---|---|---|
| Qwen3.6 | 35B | 8 GB | 16 GB | 25 GB |
| DeepSeek V4.1 Flash | 763B | 16 GB | 48 GB | 520 GB |
| Muse Spark Open | 816B | 24 GB | 48 GB | 520 GB |

### Project models on the same runtime (estimated from Q4 size, not vendor-published)

| Model | Params | Format | Min memory | Recommended | Storage (Q4) | Device fit |
|---|---|---|---|---|---|---|
| HIDra-30B (GGUF) | 30B total / 3B active | GGUF | 16 GB | 24–32 GB | ~18 GB | Mac mini M6 32GB, NVIDIA 24GB, Oracle 24GB (tight) |
| LOREA-cyber-coder-30B | 30B total / 3B active | MLX | 32 GB | 64 GB | ~18 GB | Apple Silicon only (Mac Studio M5 Ultra) |
| Qwen3-Coder-30B | 30.5B total / 3.3B active | Safetensors / GGUF | 24 GB | 32–64 GB | ~18 GB | Mac mini M6 32GB, NVIDIA 24GB, Mac Studio 256GB |

These three are small enough to run fully resident on the devices listed; SSD
offload is not required for them. Use the normal Ollama / MLX path from the main guide.

Engine: WiCi Infer, powered by the open-source InferSSD engine. It indexes expert
weights on SSD, streams cache misses into memory on demand, and schedules CPU/GPU
work around weight residency. It exposes an OpenAI-compatible API, so compatible
clients (including this repo's router and Open WebUI) can point at it directly.

### Claimed decode throughput vs llama.cpp

| Hardware | Speedup |
|---|---|
| MacBook Pro M5 Max, 48 GB unified | 6.2× |
| RTX 5060 Ti, 16 GB VRAM | 3.7× |
| RTX 5090, 32 GB VRAM | 9.8× |
| DGX Spark, 128 GB unified | 17.8× |

These are vendor-published results, not independent tests here. Treat them as
indicative only.

## Run the SSD inference engine on this machine

Official source: https://github.com/wici-ai/inferssd (Apache-2.0).
GitHub source above is the only external link kept here; no product-site URL is stored.

```bash
# macOS / Linux - DeepSeek 763B (Q8_0) from SSD
chmod +x scripts/infer-ssd-setup.sh
./scripts/infer-ssd-setup.sh deepseek serve

# terminal chat instead of web UI
./scripts/infer-ssd-setup.sh deepseek cli

# smaller model if SSD space is low
./scripts/infer-ssd-setup.sh qwen35 serve
```

Windows PowerShell:
```powershell
.\scripts\infer-ssd-setup.ps1 -Model deepseek -Action serve
```

- Web UI: `http://127.0.0.1:8080`
- OpenAI-compatible API: `http://127.0.0.1:8080/v1` — no authentication, keep on loopback
- Models cache: `~/.local/share/inferssd/models` (`%LOCALAPPDATA%\inferssd\models` on Windows); override with `--model-dir`
- Installer uses no sudo; first `-hf` run downloads the model and benchmarks the machine

Router profile after install:
```bash
python multi-agent/router.py --profile infer-ssd --task general
```
prints endpoint `http://127.0.0.1:8080/v1`.

## How this fits the project

- Use `ollama`/`llama.cpp` for the normal lite stack (8B / 6.7B models).
- Use the SSD-offload runtime when the task needs a 700B+ model but the machine has
  only 16–48 GB memory and a large NVMe drive.
- Update `router-config.json` endpoint if you run this runtime as a node; the
  router only needs a model name and an OpenAI-compatible URL.

## Limits

- Much slower than fully resident inference; token rate depends on SSD throughput.
- SSD endurance matters; use a drive with high TBW.
- Not required for the free/lite path and not required for the 3-Mac role cluster.
- No account or subscription is needed for the desktop app, but verify the current
  terms before use.

## Legal
Use only in authorized environments. ICT Act 2006 / Cyber Security Act 2023 / DMCA apply.
Model weights remain copyright of their respective owners. Setup text © Tanzir Ahmed — MIT.
