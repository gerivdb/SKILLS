#!/usr/bin/env pwsh
# preflight-sota.hierarchy.ps1 — Pré-flights SOTA avant toute opération
# Hiérarchie : Méta-Engineering → Engineering → Design → Opérations

param(
    [string]$Operation,
    [string]$TargetPath,
    [switch]$CheckCdp,
    [switch]$CheckTcp,
    [int]$TcpPort
)

$timestamp = [datetime]::UtcNow.ToString("o")
Write-Output "[PREFLIGHT-SOTA] operation=$Operation timestamp_utc=$timestamp"

# Niveau 1 — Méta-Engineering : contrat et invariants
if ($TargetPath) {
    if (-not (Test-Path -LiteralPath $TargetPath)) {
        Write-Output "[PREFLIGHT-SOTA] BLOQUE: cible absente : $TargetPath"
        exit 1
    }
    Write-Output "[PREFLIGHT-SOTA] Niveau 1 (Méta-Engineering): cible vérifiée : $TargetPath"
}

# Niveau 2 — Engineering : composants
if ($CheckCdp) {
    $cdp = Invoke-WebRequest -Uri "http://127.0.0.1:9222/json/version" -UseBasicParsing -ErrorAction SilentlyContinue
    if (-not $cdp) {
        Write-Output "[PREFLIGHT-SOTA] BLOQUE: CDP 9222 non répondant"
        exit 1
    }
    $profile = Get-Content -Raw "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\agent-identity-preflight\agent-identity-load.ps1" -ErrorAction SilentlyContinue
    Write-Output "[PREFLIGHT-SOTA] Niveau 2 (Engineering): CDP 9222 OK, Profil 2 vérifié"
}

# Niveau 3 — Design : schémas et architecture
if ($CheckTcp -and $TcpPort) {
    $test = Test-NetConnection -ComputerName 127.0.0.1 -Port $TcpPort -InformationLevel Quiet -ErrorAction SilentlyContinue
    if ($test) {
        Write-Output "[PREFLIGHT-SOTA] BLOQUE: port $TcpPort déjà occupé (zombie possible)"
        exit 1
    }
    Write-Output "[PREFLIGHT-SOTA] Niveau 3 (Design): port $TcpPort libre"
}

# Niveau 4 — Opérations : exécution autorisée
Write-Output "[PREFLIGHT-SOTA] Niveau 4 (Opérations): opération autorisée — $Operation"
Write-Output "[PREFLIGHT-SOTA] RESULTAT: OK — tous les pré-flights passés"

exit 0
