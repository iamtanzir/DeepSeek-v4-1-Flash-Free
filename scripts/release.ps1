<#
.SYNOPSIS
  Release checklist runner for Tanzir AI Studio.

.DESCRIPTION
  Runs the offline tests and the documentation checks, builds the exe,
  stages the site download, and prints the remaining manual steps
  (commit, tag, deploy). It never commits, tags or deploys on its own
  unless -Deploy is passed. Nothing here changes app behaviour.

.EXAMPLE
  powershell -File scripts\release.ps1
  powershell -File scripts\release.ps1 -Deploy
#>
param(
  [switch]$Deploy,
  [switch]$SkipExe
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

function Invoke-Step([string]$Label, [scriptblock]$Body) {
  Write-Host ""
  Write-Host "== $Label ==" -ForegroundColor Cyan
  & $Body
  if ($LASTEXITCODE -ne 0) {
    throw "$Label failed with exit code $LASTEXITCODE"
  }
}

$initText = Get-Content (Join-Path $root "desktop\studio\__init__.py") -Raw
if ($initText -notmatch 'APP_VERSION = "([^"]+)"') {
  throw "APP_VERSION not found in desktop/studio/__init__.py"
}
$version = $Matches[1]
Write-Host "Tanzir AI Studio release $version"

$changelogTop = (Select-String -Path (Join-Path $root "CHANGELOG.md") -Pattern '^## \[([0-9.]+)\]' | Select-Object -First 1).Matches[0].Groups[1].Value
if ($changelogTop -ne $version) {
  throw "CHANGELOG top version ($changelogTop) does not match APP_VERSION ($version)"
}

Push-Location $root
try {
  Invoke-Step "Offline tests" {
    # No stderr redirection here: unittest writes dots to stderr and
    # PowerShell would turn that into a terminating NativeCommandError.
    python -m unittest discover -s desktop/tests
  }

  $bash = "C:\Program Files\Git\bin\bash.exe"
  if (Test-Path $bash) {
    Invoke-Step "Documentation checks" { & $bash scripts/verify-docs.sh }
  } else {
    Write-Host "Git Bash not found - skipped verify-docs.sh (run it before tagging)."
  }

  if (-not $SkipExe) {
    $py = python -c "import PyInstaller, webview; print('ok')" 2>$null
    if ($LASTEXITCODE -eq 0 -and $py -eq "ok") {
      Invoke-Step "Build exe" {
        Push-Location (Join-Path $root "desktop")
        try { python -m PyInstaller studio.spec --noconfirm --distpath dist --workpath build }
        finally { Pop-Location }
      }
    } else {
      Write-Host "PyInstaller/pywebview not in this Python - skipped exe build."
      Write-Host "Use a venv: python -m pip install -r desktop\requirements.txt"
    }
  }

  Invoke-Step "Stage site download" {
    & (Join-Path $PSScriptRoot "build-site.ps1") | Select-Object -First 1
  }
}
finally {
  Pop-Location
}

Write-Host ""
Write-Host "Release $version is staged. Remaining manual steps:" -ForegroundColor Green
Write-Host "  git add -A && git commit -m `"release v$version`" && git push origin main"
Write-Host "  git tag v$version && git push origin v$version"
if ($Deploy) {
  Write-Host "  (deploying now)"
  Push-Location $root
  try {
    $env:WRANGLER_HIDE_BANNER = "true"
    npx --yes wrangler deploy
  }
  finally { Pop-Location }
} else {
  Write-Host "  npx wrangler deploy   (or re-run with -Deploy)"
}
