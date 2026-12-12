#!/usr/bin/env pwsh
# citizen-auditor-citizen-skill.ps1 — Wrapper d'invocation du citizen CITIZEN_AUDITOR (ENV2)
# Vérifie la conformité des citoyens aux règles de gouvernance et détecte les dérives.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\citizen-auditor") -ErrorAction Stop

Write-Output "[CITIZEN-AUDITOR-CITIZEN-SKILL] Invocation du citizen CITIZEN_AUDITOR (ENV2)"
Write-Output "[CITIZEN-AUDITOR-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[CITIZEN-AUDITOR-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[CITIZEN-AUDITOR-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen CITIZEN_AUDITOR
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[CITIZEN-AUDITOR-CITIZEN-SKILL] Échec de l'invocation du citizen CITIZEN_AUDITOR (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
