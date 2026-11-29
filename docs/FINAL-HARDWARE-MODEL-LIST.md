# Final Hardware & Model List — DeepSeek v4.1 Flash & Coder (Self-Hosted AI Studio)

**Source:** LM Studio / local runtime parameter guide + online verification (HF, Ollama, llama.cpp).

## 1. RAM/VRAM rule (Q4 compression)
- **~0.6 GB per 1B params** (Q4) + extra headroom for KV cache
- Example: Llama 3.3 70B ≈ 42.5 GB
- Model load ≠ fast run (speed depends on memory bandwidth)

| PC / Memory | Max model (Q4) |
|---|---|
| 16 GB RAM | 12–14B |
| 32 GB RAM | 30B |
| 64 GB RAM | 70B (tight & slow) |
| 128 GB unified (Strix Halo / Mac Studio) | 120B (MoE better) |
| 192 GB unified (EVO-X5 Pro) | 200B+ |
| 512 GB (Mac Studio M5 Ultra) | ~600B+ |

## 2. Recommended PC for coding (up to 30B)
- **Fastest:** 24 GB VRAM NVIDIA GPU (used RTX 3090), 64 GB RAM, modern 8-core CPU, 1–2 TB NVMe SSD
- **Easy & small:** 64 GB mini PC (slower than GPU PC)
- **Mac:** Mac mini M6 32 GB (or Mac Studio 64 GB+)

## 3. Final AI Model → Hardware mapping (tomar project)

| Model | Format | Size (Q4) | Min RAM/VRAM | Best device | Use case |
|---|---|---|---|---|---|
| **DeepSeek 4.1 Flash** | Ollama (Metal/CUDA) | ~4 GB | 8 GB | Mac / NVIDIA / Oracle 24 GB | General chat (Bangla/English) |
| **DeepSeek Coder 6.7b** | Ollama (Metal/CUDA) | ~4 GB | 8 GB | Mac / NVIDIA / Oracle 24 GB | Code (small) |
| **DeepSeek Coder 33b** | Ollama (Metal/CUDA) | ~20 GB | 24 GB+ | Mac Studio 32 GB+ / NVIDIA 24 GB | Code (large) |
| **Qwen3-Coder-30B-A3B** | Ollama / MLX | ~18 GB | 24 GB+ | Mac Studio 32 GB+ / NVIDIA 24 GB | Code (agentic, 30B) |
| **HIDra-30B-A3B** | GGUF (llama.cpp/Ollama) | ~18 GB | 24 GB+ | Mac / NVIDIA / Oracle 24 GB | Uncensored payload (XSS/SQLi/SSRF/CmdInj) |
| **LOREA-cyber-coder-30B** | MLX (Apple Silicon) | ~18 GB | 32 GB+ unified | Mac Studio 64 GB+ (MLX) | Ethical cyber coder (rejects unauthorized) |
| **Qwen2.5-VL** | Ollama / MLX | ~5 GB | 8 GB | Mac / NVIDIA / Oracle 24 GB | Vision (screen/UI/image) |
| **Wan 2.2 (TI2V-5B)** | Diffusers (Metal/CUDA) | ~10 GB | 24 GB+ VRAM | NVIDIA RTX 4090/5090 / Mac (limited) | Text/Image-to-Video |

## 4. Single-device scenarios (device size)

### A) Mac Studio 128 GB+ (recommended — all models resident)
- ✅ DeepSeek 4.1 Flash + Coder 6.7b/33b
- ✅ Qwen3-Coder-30B
- ✅ HIDra-30B (GGUF via llama.cpp)
- ✅ LOREA-30B (MLX native)
- ✅ Qwen2.5-VL
- ✅ Wan 2.2 (Metal, limited)
- **Total RAM used:** ~80-100 GB (all resident needs 128 GB+; 64 GB works with on-demand sequential load only)

### B) Mac Studio 32 GB (budget Mac)
- ✅ DeepSeek 4.1 Flash + Coder 6.7b
- ✅ Qwen2.5-VL
- ✅ HIDra-30B (Q4, tight)
- ⚠️ Qwen3-Coder-30B (tight)
- ⚠️ LOREA-30B (tight)
- ❌ Wan 2.2 (VRAM lagbe)

### C) NVIDIA 24 GB GPU PC (RTX 3090/4090)
- ✅ DeepSeek 4.1 Flash + Coder 6.7b/33b
- ✅ Qwen3-Coder-30B
- ✅ HIDra-30B (GGUF)
- ✅ Qwen2.5-VL
- ✅ Wan 2.2 (CUDA)
- ❌ LOREA-30B (requires MLX)

### D) Oracle Free 24 GB (budget VPS)
- ✅ DeepSeek 4.1 Flash + Coder 6.7b
- ✅ Qwen2.5-VL
- ✅ HIDra-30B (Q4)
- ⚠️ Qwen3-Coder-30B (tight)
- ❌ LOREA-30B (requires MLX)
- ❌ Wan 2.2 (requires GPU)

## 5. Best device for tomar project (all models)
- **Mac Studio M5 Ultra 128 GB+** — 30B-class models on one device, MLX + Metal, $0 cloud, fully offline; flagship needs 512 GB+ or cluster/SSD
- **Alternative:** Mac Studio M5 Ultra (LOREA MLX + Wan Metal) or a role-based cluster: Mac for LOREA + NVIDIA PC for Wan CUDA (Apple Silicon has no eGPU support)

## 6. Credits & Legal
- DeepSeek 4.1 Flash / Coder © DeepSeek (@deepseek-ai)
- Qwen3-Coder-30B © Qwen (Alibaba)
- HIDra-30B-A3B © SAPSAN-SKLEP
- LOREA-cyber-coder-30B © Soaperloafidksum
- Qwen2.5-VL © Qwen team
- Wan 2.2 © Wan team
- Ollama, Open WebUI, Docker, Cloudflare, GPT4All, LM Studio, Guaardvark — respective licenses
- Setup scripts/docs © Tanzir Ahmed — MIT (LICENSE)
- **Use only authorized environments** — ICT Act 2006 / Cyber Security Act 2023 / DMCA
- Report infringement: GitHub Issues
