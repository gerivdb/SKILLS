#!/usr/bin/env pwsh
# gate-skill-first.ps1 — Gate de pré-vol bloquant (ADR-005 R-1, R-5)
#
# Objectif : Bloquer la création d'un script inline quand un skill existant
# couvre déjà le besoin. Ce gate doit être invoqué AVANT toute écriture de
# code Python, PowerShell, Bash ou Zig.
#
# Usage :
#   pwsh -File gate-skill-first.ps1 -Intent "<description du besoin>" -TentativeInline <true|false>
#
# Sortie :
#   - Si skill trouvé et tentative inline : BLOQUÉ, exit 1 (utiliser le skill)
#   - Si skill trouvé et pas de tentative inline : OK, exit 0
#   - Si aucun skill trouvé : OK, exit 0 (création de skill autorisée)
#   - Erreur : exit 2

param(
    [Parameter(Mandatory=$true)]
    [string]$Intent,

    [Parameter(Mandatory=$true)]
    [string]$TentativeInline,

    [string]$PreflightPath = "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-preflight-check\skill-preflight-check.ps1"
)

$ErrorActionPreference = "Stop"
$timestamp = (Get-Date).ToUniversalTime().ToString("o")

# Normaliser le booléen
$tentativeInlineBool = [bool]::Parse($TentativeInline)

Write-Output "[GATE_SKILL_FIRST] Début — $timestamp"
Write-Output "[GATE_SKILL_FIRST] Intent : $Intent"
Write-Output "[GATE_SKILL_FIRST] Tentative inline : $tentativeInlineBool"

if (-not (Test-Path -LiteralPath $PreflightPath)) {
    Write-Output "[GATE_SKILL_FIRST] ERREUR : skill-preflight-check.ps1 introuvable : $PreflightPath"
    exit 2
}

# 1. Exécuter le préflight
$preflightResult = & pwsh -NoProfile -ExecutionPolicy Bypass -File $PreflightPath -Intent $Intent 2>&1
$preflightExit = $LASTEXITCODE

# 1bis. Extraire l'IntentHash du résultat du préflight (si un skill est trouvé)
$intentHashFromPreflight = $null
foreach ($line in $preflightResult) {
    if ($line -match 'IntentHash\s*:\s*(\S+)') {
        $intentHashFromPreflight = $Matches[1]
        break
    }
}

Write-Output "[GATE_SKILL_FIRST] Préflight exit code : $preflightExit"
if ($intentHashFromPreflight) {
    Write-Output "[GATE_SKILL_FIRST] IntentHash détecté : $intentHashFromPreflight"
}

# 2. Décision
if ($preflightExit -eq 0) {
    # Un skill existe
    # R-04 : rejeter tout skill sans IntentHash valide
    if (-not $intentHashFromPreflight -or $intentHashFromPreflight -eq '') {
        Write-Output "[GATE_SKILL_FIRST] BLOQUÉ : Skill trouvé sans IntentHash valide."
        Write-Output "[GATE_SKILL_FIRST] Règle R-04 : tout skill passé par le gate doit porter un IntentHash valide."
        Write-Output "[GATE_SKILL_FIRST] Fin — $timestamp — BLOQUÉ (intent_hash manquant)"
        exit 1
    }
    if ($tentativeInlineBool) {
        Write-Output "[GATE_SKILL_FIRST] BLOQUÉ : Un skill existant couvre ce besoin."
        Write-Output "[GATE_SKILL_FIRST] Règle R-1 : Interdiction de script ad-hoc quand un skill existe."
        Write-Output "[GATE_SKILL_FIRST] Règle R-2 : Utiliser le skill tel quel, pas de duplication ni réécriture."
        Write-Output "[GATE_SKILL_FIRST] Action requise : Utiliser le skill trouvé par le préflight."
        Write-Output "[GATE_SKILL_FIRST] Fin — $timestamp — BLOQUÉ"
        exit 1
    } else {
        Write-Output "[GATE_SKILL_FIRST] OK : Skill existant trouvé, pas de tentative inline."
        Write-Output "[GATE_SKILL_FIRST] Fin — $timestamp — OK"
        exit 0
    }
} elseif ($preflightExit -eq 1) {
    # Aucun skill trouvé
    Write-Output "[GATE_SKILL_FIRST] OK : Aucun skill existant ne couvre ce besoin."
    Write-Output "[GATE_SKILL_FIRST] Règle R-3 : Création d'un nouveau skill autorisée (canonique, frontmatter, intent_hash, tests, index)."
    Write-Output "[GATE_SKILL_FIRST] Fin — $timestamp — OK (création skill autorisée)"
    exit 0
} else {
    # Erreur du préflight
    Write-Output "[GATE_SKILL_FIRST] ERREUR : Préflight a échoué (exit $preflightExit)."
    Write-Output "[GATE_SKILL_FIRST] Fin — $timestamp — ERREUR"
    exit 2
}
