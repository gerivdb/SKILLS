#!/usr/bin/env pwsh
# kiva-ci-runner-citizen-skill.ps1 — Wrapper d'invocation du citizen KIVA_CI_RUNNER (ENV2)
# Déclenche le CI local (KIVA-CLI) pour valider les modifications de code.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\kiva-cli") -ErrorAction Stop

Write-Output "[KIVA-CI-RUNNER-CITIZEN-SKILL] Invocation du citizen KIVA_CI_RUNNER (ENV2)"
Write-Output "[KIVA-CI-RUNNER-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[KIVA-CI-RUNNER-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[KIVA-CI-RUNNER-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen KIVA_CI_RUNNER
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[KIVA-CI-RUNNER-CITIZEN-SKILL] Échec de l'invocation du citizen KIVA_CI_RUNNER (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
