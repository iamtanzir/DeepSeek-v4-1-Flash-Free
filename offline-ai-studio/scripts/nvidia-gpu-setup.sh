#!/usr/bin/env bash
set -euo pipefail
# Offline AI Studio — NVIDIA GPU PC (Linux) setup
# Hardware: RTX 4090/5090 24GB+ VRAM, CUDA 12.x
# Models: HIDra-30B (GGUF) + Qwen2.5-VL + Wan 2.2 + Guaardvark

echo "=== Offline AI Studio — NVIDIA GPU Setup ==="

# 1. Docker + NVIDIA Container Toolkit
curl -fsSL https://get.docker.com | sudo sh
sudo apt install -y nvidia-container-toolkit
sudo systemctl restart docker

# 2. Ollama with CUDA
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5-vl:7b

# 3. Video gen (Wan 2.2) — pip install diffusers
# 4. Guaardvark self-hosted (CUDA mode)
echo "Download HIDra GGUF: https://huggingface.co/SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec"
echo "Download LOREA MLX (Mac only) — for NVIDIA use GGUF/cuda"
echo "=== Done ==="
