#!/usr/bin/env pwsh
# Wrapper m3-pwsh7.ps1 — invoque PowerShell 7 pour les skills M3
# Évite l'usage de pwsh 5.1 qui ne supporte pas #requires -Version 7.0

param(
    [Parameter(Mandatory=$true)]
    [string]$ScriptPath,

    [Parameter(Mandatory=$false)]
    [string[]]$Args = @()
)

$ErrorActionPreference = "Stop"

# Vérification que pwsh 7 est disponible
$pwshCmd = Get-Command pwsh -ErrorAction SilentlyContinue
if (-not $pwshCmd) {
    Write-Host "ERREUR : pwsh (PowerShell 7) introuvable. Installez PowerShell 7."
    exit 1
}

$pwshVersion = $pwshCmd.Version
if ($pwshVersion.Major -lt 7) {
    Write-Host "ERREUR : PowerShell 7 requis, version trouvée : $($pwshVersion)"
    exit 1
}

Write-Host "[M3-PWSH7] Exécution de $ScriptPath avec pwsh $($pwshVersion.Major).$($pwshVersion.Minor)"

& pwsh -NoProfile -WindowStyle Hidden -File $ScriptPath @Args
$exitCode = $LASTEXITCODE

if ($exitCode -ne 0) {
    Write-Host "[M3-PWSH7] Échec avec code de sortie $exitCode"
}

exit $exitCode
