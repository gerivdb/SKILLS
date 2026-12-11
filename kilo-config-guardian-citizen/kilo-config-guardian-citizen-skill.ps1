#!/usr/bin/env pwsh
# kilo-config-guardian-citizen-skill.ps1 — Wrapper d'invocation du citizen KILO_CONFIG_GUARDIAN (ENV2)
# Surveille kilo.jsonc en temps réel et détecte les dérives de configuration.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\kilo-config-guardian") -ErrorAction Stop

Write-Output "[KILO-CONFIG-GUARDIAN-CITIZEN-SKILL] Invocation du citizen KILO_CONFIG_GUARDIAN (ENV2)"
Write-Output "[KILO-CONFIG-GUARDIAN-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[KILO-CONFIG-GUARDIAN-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[KILO-CONFIG-GUARDIAN-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen KILO_CONFIG_GUARDIAN
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[KILO-CONFIG-GUARDIAN-CITIZEN-SKILL] Échec de l'invocation du citizen KILO_CONFIG_GUARDIAN (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
