param(
  [ValidateSet('deepseek','muse','qwen35','qwen38','gemma')][string]$Model = 'deepseek',
  [ValidateSet('serve','cli')][string]$Action = 'serve'
)
# InferSSD setup for Windows (PowerShell).
# Official source: https://github.com/wici-ai/inferssd
# No external product link is stored in this repo.

$map = @{
  deepseek = 'mrfakename/DeepSeek-V4.1-Flash-1017-GGUF'
  muse     = 'unsloth/Muse-Spark-Open-816B-A42B-GGUF'
  qwen35   = 'unsloth/Qwen3.6-35B-A3B-GGUF'
  qwen38   = 'bartowski/Qwen3.8-Flash-Next-GGUF'
  gemma    = 'google/gemma-4-E4B-it-qat-q4_0-gguf'
}
$hf = $map[$Model]
$dir = Join-Path $env:LOCALAPPDATA 'inferssd\models'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Write-Host "Model: $hf | Action: $Action | Dir: $dir"

if (-not (Get-Command inferssd -ErrorAction SilentlyContinue)) {
  Write-Host "Installing InferSSD..."
  irm https://github.com/wici-ai/inferssd/releases/latest/download/install.ps1 | iex
  Write-Host "Reload PowerShell PATH if inferssd is not found."
}

if ($Action -eq 'cli') {
  inferssd cli -hf $hf --model-dir $dir
} else {
  Write-Host "Web UI: http://127.0.0.1:8080 | API: http://127.0.0.1:8080/v1 (no auth)"
  inferssd serve -hf $hf --model-dir $dir
}
