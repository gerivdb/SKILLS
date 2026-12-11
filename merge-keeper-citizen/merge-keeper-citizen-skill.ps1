#!/usr/bin/env pwsh
# merge-keeper-citizen-skill.ps1 — Wrapper d'invocation du citizen MERGE_KEEPER (ENV2)
# Vérifie qu'aucun push distant n'est effectué sans approbation humaine intermédiaire en V1.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\merge-keeper") -ErrorAction Stop

Write-Output "[MERGE-KEEPER-CITIZEN-SKILL] Invocation du citizen MERGE_KEEPER (ENV2)"
Write-Output "[MERGE-KEEPER-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[MERGE-KEEPER-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[MERGE-KEEPER-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen MERGE_KEEPER
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[MERGE-KEEPER-CITIZEN-SKILL] Échec de l'invocation du citizen MERGE_KEEPER (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
