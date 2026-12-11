#!/usr/bin/env pwsh
# cline-dev-citizen-skill.ps1 — Wrapper d'invocation du citizen CLINE-DEV (ENV2)
# Permet à Cline d'écrire du code, déclencher le CI local, préparer des merges et ouvrir/fermer des shards.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\cline-dev") -ErrorAction Stop

Write-Output "[CLINE-DEV-CITIZEN-SKILL] Invocation du citizen Cline-DEV (ENV2)"
Write-Output "[CLINE-DEV-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[CLINE-DEV-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[CLINE-DEV-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen Cline-DEV
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[CLINE-DEV-CITIZEN-SKILL] Échec de l'invocation du citizen Cline-DEV (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
