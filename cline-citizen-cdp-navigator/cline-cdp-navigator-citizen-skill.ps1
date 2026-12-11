#!/usr/bin/env pwsh
# cline-cdp-navigator-citizen-skill.ps1 — Wrapper d'invocation du citizen CLINE_CDP_NAVIGATOR (ENV2)
# Permet à Cline d'exprimer des intentions de navigation (cdp_navigate, cdp_extract, cdp_diagnostic, chrom_profile_verify)
# et de les faire exécuter par les citizens CDP existants.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\cline-cdp-navigator") -ErrorAction Stop

Write-Output "[CLINE_CDP_NAVIGATOR-CITIZEN-SKILL] Invocation du citizen CLINE_CDP_NAVIGATOR (ENV2)"
Write-Output "[CLINE_CDP_NAVIGATOR-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[CLINE_CDP_NAVIGATOR-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[CLINE_CDP_NAVIGATOR-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen CLINE_CDP_NAVIGATOR
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[CLINE_CDP_NAVIGATOR-CITIZEN-SKILL] Échec de l'invocation du citizen CLINE_CDP_NAVIGATOR (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
