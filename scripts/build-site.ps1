# Build the landing page for deployment.
# Copies the packaged desktop app into site/downloads/ (it is not committed).
#
#   powershell -File scripts/build-site.ps1
#   npx wrangler deploy            # Cloudflare Workers static assets
#   # or: drag site/ into Cloudflare Pages
#
# Prerequisite: build the app first:
#   cd desktop; python -m PyInstaller studio.spec --noconfirm

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$exe = Join-Path $root "desktop\dist\Tanzir AI Studio.exe"
$dest = Join-Path $root "site\downloads\Tanzir-AI-Studio.exe"

if (-not (Test-Path $exe)) {
  throw "Build the desktop app first: cd desktop; python -m PyInstaller studio.spec --noconfirm"
}

New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force | Out-Null
Copy-Item $exe $dest -Force

$mb = "{0:N1} MB" -f ((Get-Item $dest).Length / 1MB)
Write-Host "site/downloads/Tanzir-AI-Studio.exe  ($mb)"

# Publish a checksum so people can verify the download before running it.
$hash = (Get-FileHash $dest -Algorithm SHA256).Hash
$sums = Join-Path (Split-Path -Parent $dest) "SHA256SUMS.txt"
Set-Content -Path $sums -Value "$hash  Tanzir-AI-Studio.exe" -Encoding ascii
Write-Host "site/downloads/SHA256SUMS.txt  ($hash)"
Write-Host ""
Write-Host "Deploy with one of:"
Write-Host "  npx wrangler deploy                       # Workers static assets"
Write-Host "  npx wrangler pages deploy site            # Pages (first run asks for a project)"
Write-Host "  (or upload the site/ folder in the Cloudflare dashboard)"
