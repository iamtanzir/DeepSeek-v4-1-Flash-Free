#!/usr/bin/env bash
set -euo pipefail
# Offline AI Studio — Mac Studio (Apple Silicon) setup
# Models: HIDra-30B (uncensored GGUF) + LOREA-cyber-coder-30B (MLX) + Qwen2.5-VL + Wan 2.2
# Framework: Guaardvark (self-hosted, no cloud API)
# Hardware: Mac Studio M5 Ultra (up to 512GB) or Mac mini M6 (up to 32GB), MLX-optimized

echo "=== Offline AI Studio — Mac Studio Setup ==="

# 0. Verify hardware (Apple Silicon + unified memory)
if [ "$(uname -s)" != "Darwin" ]; then echo "ERROR: this script is for macOS only"; exit 1; fi
CHIP=$(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo "Apple Silicon")
RAM_GB=$(( $(sysctl -n hw.memsize) / 1024 / 1024 / 1024 ))
echo "Chip: $CHIP | Unified memory: ${RAM_GB}GB"
if [ "$RAM_GB" -lt 32 ]; then echo "WARN: 30B models require 32GB+; use mac-12gb profile (DeepSeek Coder 6.7B only)"; fi
if [ "$RAM_GB" -ge 256 ]; then echo "Profile: mac-256gb (Mac Studio M5 Ultra class) - all models available"; elif [ "$RAM_GB" -ge 32 ]; then echo "Profile: mac-32gb (Mac mini M6 class) - sequential load"; else echo "Profile: mac-12gb - code model only"; fi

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
