#!/usr/bin/env pwsh
# cline-citizen-skill.ps1 — Wrapper d'invocation du citizen CLINE (ENV2, read_only)
# Invoque le citizen CLINE pour lecture, audit et diagnostic dans l'environnement ENV2.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\cline") -ErrorAction Stop

Write-Output "[CLINE-CITIZEN-SKILL] Invocation du citizen CLINE (ENV2, read_only)"
Write-Output "[CLINE-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[CLINE-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[CLINE-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen Cline
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[CLINE-CITIZEN-SKILL] Échec de l'invocation du citizen CLINE (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
