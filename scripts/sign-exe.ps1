# Sign the built Tanzir AI Studio executable with an Authenticode
# code-signing certificate.
#
# Why: Windows SmartScreen reads "Publisher" from the signing certificate.
# An unsigned .exe always shows "Unknown publisher" - the version resource
# (CompanyName: Tanzir Ahmed) does NOT count.
#
# Three modes, from the repo root:
#   powershell -File scripts/sign-exe.ps1 -SelfSign   # local identity (this PC only)
#   powershell -File scripts/sign-exe.ps1 -Pfx C:\path\cert.pfx
#   powershell -File scripts/sign-exe.ps1 -Thumbprint ABCD1234...
#   powershell -File scripts/sign-exe.ps1 -Verify
#
# -SelfSign creates (once) a code-signing certificate "CN=Tanzir Ahmed" in
# Cert:\CurrentUser\My, trusts it for this user only (Root + TrustedPublisher)
# and signs with it. Other PCs do not trust it, so they still warn; a
# certificate from a public CA is the only way to show the name everywhere.
# To undo: Remove-Item Cert:\CurrentUser\Root\<thumbprint>,
#          Remove-Item Cert:\CurrentUser\TrustedPublisher\<thumbprint>,
#          Remove-Item Cert:\CurrentUser\My\<thumbprint>

param(
  [string]$Pfx = "",
  [string]$Thumbprint = "",
  [switch]$SelfSign,
  [switch]$Verify
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$exe = Join-Path $root "desktop\dist\Tanzir AI Studio.exe"
$subject = "CN=Tanzir Ahmed, O=Tanzir Ahmed, C=BD"
$keepDir = Join-Path $env:LOCALAPPDATA "TanzirAIStudio\signing"

if ($Verify) {
  if (-not (Test-Path $exe)) { throw "No built executable at $exe. Build it first." }
  $sig = Get-AuthenticodeSignature $exe
  [pscustomobject]@{
    File = $exe
    Status = $sig.Status
    Publisher = if ($sig.SignerCertificate) { $sig.SignerCertificate.Subject } else { "none (unsigned)" }
    ValidUntil = if ($sig.SignerCertificate) { $sig.SignerCertificate.NotAfter } else { $null }
  } | Format-List
  exit 0
}

if (-not (Test-Path $exe)) {
  throw "No built executable at $exe. Build it first: cd desktop; python -m PyInstaller studio.spec --noconfirm"
}

if ($SelfSign) {
  $cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert |
    Where-Object { $_.Subject -like "CN=Tanzir Ahmed*" -and $_.NotAfter -gt (Get-Date) } |
    Sort-Object NotAfter -Descending |
    Select-Object -First 1

  if (-not $cert) {
    $cert = New-SelfSignedCertificate -Type CodeSigningCert -Subject $subject `
      -KeyAlgorithm RSA -KeyLength 3072 -HashAlgorithm SHA256 `
      -CertStoreLocation Cert:\CurrentUser\My -NotAfter (Get-Date).AddYears(3)
    New-Item -ItemType Directory -Path $keepDir -Force | Out-Null
    Export-Certificate -Cert $cert -FilePath (Join-Path $keepDir "TanzirAhmed.cer") | Out-Null
    Write-Host "Created $($cert.Subject) ($($cert.Thumbprint))"
  } else {
    Write-Host "Reusing $($cert.Subject) ($($cert.Thumbprint))"
  }

  # Trust it for this user only, so Windows treats the signature as valid here.
  $cer = Join-Path $keepDir "TanzirAhmed.cer"
  if (-not (Test-Path $cer)) {
    New-Item -ItemType Directory -Path $keepDir -Force | Out-Null
    Export-Certificate -Cert $cert -FilePath $cer | Out-Null
  }
  foreach ($store in @("Root", "TrustedPublisher")) {
    $path = "Cert:\CurrentUser\$store"
    if (-not (Get-ChildItem $path | Where-Object { $_.Thumbprint -eq $cert.Thumbprint })) {
      Import-Certificate -FilePath $cer -CertStoreLocation $path | Out-Null
      Write-Host "Trusted in $path"
    }
  }
} elseif ($Pfx) {
  if (-not (Test-Path $Pfx)) { throw "Certificate file not found: $Pfx" }
  $secure = Read-Host -AsSecureString "Certificate password"
  $cert = Get-PfxCertificate -FilePath $Pfx -Password $secure
} elseif ($Thumbprint) {
  $cert = Get-Item "Cert:\CurrentUser\My\$Thumbprint"
} else {
  throw "Pass -SelfSign, -Pfx <file> or -Thumbprint <thumbprint> (or -Verify). See the header of this script."
}

$eku = $cert.EnhancedKeyUsageList | ForEach-Object { $_.ObjectId.Value }
if ($eku -and $eku -notcontains "1.3.6.1.5.5.7.3.3") {
  Write-Warning "This certificate has no Code Signing EKU; Windows may ignore the signature."
}

$sig = Set-AuthenticodeSignature -FilePath $exe -Certificate $cert `
  -HashAlgorithm SHA256 -TimestampServer "http://timestamp.digicert.com"

Write-Host "Signature: $($sig.Status)"
if ($sig.Status -ne "Valid") {
  Write-Host $sig.StatusMessage
  exit 1
}
Write-Host "Signed $exe as $($cert.Subject)"
Write-Host "Next: powershell -File scripts/build-site.ps1; npx wrangler deploy"
