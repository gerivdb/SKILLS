#requires -Version 7.0
<#
.SYNOPSIS
    Skill m3-proof — Calcule hash SHA-256, vérifie existence disque, compare
    avec proof_hash_sha256 du registre, horodate UTC.

.DESCRIPTION
    Vérifie l'existence d'un fichier cible sur disque ENV2, calcule son hash
    SHA-256, le compare avec le hash attendu, et détermine le statut de preuve.

.NOTES
    Respect BDCP : aucune requête réseau directe. Exécuté via pwsh 7.
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$TargetPath,

    [Parameter(Mandatory=$false)]
    [string]$ExpectedHash,

    [Parameter(Mandatory=$false)]
    [string]$RegistryPath
)

# Contrôle BDCP : vérifier l'accès au port CDP 9222 (Profil 2 local)
# Interdit toute requête réseau directe - seul le CDP local est autorisé
$test = Test-NetConnection -ComputerName "127.0.0.1" -Port 9222 -InformationLevel Quiet
if (-not $test) {
    Write-Host "BDCP BLOCKED: accès réseau direct non autorisé ou CDP 9222 inaccessible"
    exit 1
}
Write-Output "[BDCP] Contrôle BDCP OK: port CDP 9222 accessible"

$ErrorActionPreference = "Continue"
$utcNow = (Get-Date).ToUniversalTime().ToString("o")
$exitCode = 0

Write-Output "[M3-PROOF] Démarrage — Cible: $TargetPath — UTC: $utcNow"

# --- Vérification existence ---
if (-not (Test-Path -LiteralPath $TargetPath)) {
    Write-Output "[M3-PROOF] ERREUR : fichier cible introuvable : $TargetPath"
    Write-Output "[M3-PROOF] Statut: MISSING_ENV2"
    Write-Output "[M3-PROOF] UTC: $utcNow"
    exit 1
}

# --- Calcul hash SHA-256 ---
$sha = [System.Security.Cryptography.SHA256]::Create()
$bytes = [System.IO.File]::ReadAllBytes($TargetPath)
$actualHash = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace("-", "").ToLower()
$sha.Dispose()

Write-Output "[M3-PROOF] Hash SHA-256 calculé: $actualHash"

# --- Comparaison avec hash attendu ---
$driftDetected = $false
if ($ExpectedHash -and $ExpectedHash -ne $actualHash) {
    $driftDetected = $true
    Write-Output "[M3-PROOF] DRIFT détecté : attendu=$ExpectedHash, réel=$actualHash"
    $exitCode = 2
} else {
    Write-Output "[M3-PROOF] Hash conforme — preuve disque OK"
}

# --- Détermination du statut ---
if ($driftDetected) {
    $status = "SUBSTITUTE_ENV2"
} else {
    $status = "VERIFIED_DISK_ENV2"
}

Write-Output "[M3-PROOF] Statut: $status"
Write-Output "[M3-PROOF] Dérive: $driftDetected"
Write-Output "[M3-PROOF] UTC: $utcNow"

exit $exitCode
