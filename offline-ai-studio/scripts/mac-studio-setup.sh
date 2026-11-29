#!/usr/bin/env bash
set -euo pipefail
# Offline AI Studio — Mac Studio (Apple Silicon) setup
# Models: HIDra-30B (uncensored GGUF) + LOREA-cyber-coder-30B (MLX) + Qwen2.5-VL + Wan 2.2
# Framework: Guaardvark (self-hosted, no cloud API)
# Hardware: Mac Studio M5/M6 Ultra 128GB+ (MLX-optimized)

echo "=== Offline AI Studio — Mac Studio Setup ==="

# 1. Homebrew + Ollama + MLX
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install ollama
brew install python@3.11

# 2. Vision model (Qwen2.5-VL)
ollama pull qwen2.5-vl:7b

# 3. Cybersec code models
# HIDra (GGUF, uncensored) — download from HF
# LOREA (MLX, ethical) — download from HF
mkdir -p ~/models
echo "Download HIDra-30B-A3B GGUF: https://huggingface.co/SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec"
echo "Download LOREA-cyber-coder-30B MLX: https://huggingface.co/Soaperloafidksum/LOREA-cyber-coder-30B-A3B-v5.1"

# 4. Guaardvark self-hosted
# git clone https://github.com/.../guaardvark (verify official repo)
# pip install -r requirements.txt
# python main.py

echo "=== Setup checklist ==="
echo "1. Ollama + Qwen2.5-VL ready"
echo "2. Download HIDra + LOREA from HF (links above)"
echo "3. Install Guaardvark (official repo) — orchestrates coding + vision + video + cybersec"
echo "4. MCP integrate with Claude Code / Cursor / Gemini CLI (optional)"
echo "Done!"
