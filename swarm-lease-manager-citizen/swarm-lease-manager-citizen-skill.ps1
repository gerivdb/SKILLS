#!/usr/bin/env pwsh
# swarm-lease-manager-citizen-skill.ps1 — Wrapper d'invocation du citizen SWARM_LEASE_MANAGER (ENV2)
# Permet à Cline d'obtenir et de libérer des baux Swarm pour ses opérations d'écriture.

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$citizenRoot = Resolve-Path (Join-Path $scriptDir "..\..\L3-CITIZENS\CITIZENS\citizens\shard-manager") -ErrorAction Stop

Write-Output "[SWARM-LEASE-MANAGER-CITIZEN-SKILL] Invocation du citizen SWARM_LEASE_MANAGER (ENV2)"
Write-Output "[SWARM-LEASE-MANAGER-CITIZEN-SKILL] Répertoire citizen : $citizenRoot"

# Vérification que CITIZEN.md existe
$citizenMd = Join-Path $citizenRoot "CITIZEN.md"
if (-not (Test-Path -LiteralPath $citizenMd)) {
    Write-Error "[SWARM-LEASE-MANAGER-CITIZEN-SKILL] CITIZEN.md introuvable : $citizenMd"
    exit 1
}

# Affichage de la définition du citizen
Get-Content -LiteralPath $citizenMd

# Vérification que run.ps1 existe
$runPs1 = Join-Path $citizenRoot "run.ps1"
if (-not (Test-Path -LiteralPath $runPs1)) {
    Write-Error "[SWARM-LEASE-MANAGER-CITIZEN-SKILL] run.ps1 introuvable : $runPs1"
    exit 1
}

# Invocation du citizen SWARM_LEASE_MANAGER
& pwsh -NoProfile -ExecutionPolicy Bypass -File $runPs1

if ($LASTEXITCODE -ne 0) {
    Write-Error "[SWARM-LEASE-MANAGER-CITIZEN-SKILL] Échec de l'invocation du citizen SWARM_LEASE_MANAGER (code : $LASTEXITCODE)"
    exit $LASTEXITCODE
}

exit 0
