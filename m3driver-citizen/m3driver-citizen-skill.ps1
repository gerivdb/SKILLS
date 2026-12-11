#!/usr/bin/env pwsh
# m3driver-citizen-skill.ps1 — Wrapper d'invocation du citizen M3_DRIVER (ENV2)
# Orchestre l'exécution des citoyens L3.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\citizen-m3driver") -ErrorAction Stop

Write-Output "[M3DRIVER-CITIZEN-SKILL] Invocation du citizen M3_DRIVER (ENV2)"
Write-Output "[M3DRIVER-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[M3DRIVER-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[M3DRIVER-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen M3 Driver
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[M3DRIVER-CITIZEN-SKILL] Échec de l'invocation du citizen M3_DRIVER (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
