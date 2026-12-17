<#  Skill Pointeur Chain Checker — check.ps1  #>
# Vérifie qu'aucun pointeur ne pointe vers un autre pointeur (chaînage interdit)
# sauf déclaration explicite chain: true.

param(
    [Parameter(Mandatory=$true)]
    [string]$Directory,

    [Parameter(Mandatory=$false)]
    [string]$Actor = "system"
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$skillsDir = Split-Path -Parent $scriptDir
$skillsRoot = Split-Path -Parent $skillsDir
$repoRoot = Split-Path -Parent $skillsDir  # SKILLS/
$chainValidator = Join-Path $repoRoot "engines/pointeur-chain-validator.py"

Write-Host "[BDCP-GUARDIAN-CHAIN] Vérification des chaînes de pointeurs dans: $Directory" -ForegroundColor Cyan

$chainErrors = & python $chainValidator $Directory | ConvertFrom-Json

if ($chainErrors.Count -eq 0) {
    Write-Host "[BDCP-GUARDIAN-CHAIN] Aucun chaînage de pointeur interdit détecté." -ForegroundColor Green
    exit 0
}

Write-Host "[BDCP-GUARDIAN-CHAIN] $($chainErrors.Count) chaîne(s) de pointeur interdit(s) détectée(s)." -ForegroundColor Red
foreach ($error in $chainErrors) {
    Write-Host "  - $($error.pointer_id) dans $($error.file)" -ForegroundColor Red
    foreach ($e in $error.errors) {
        Write-Host "    * $e" -ForegroundColor Red
    }
}

exit 1
