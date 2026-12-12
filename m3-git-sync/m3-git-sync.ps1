#requires -Version 7.0
<#
.SYNOPSIS
    Skill m3-git-sync — Commit atomique (max 3 fichiers) + push vers le remote
    approprié, avec vérification préalable du remote et de la branche.

.DESCRIPTION
    Vérifie le remote et la branche, stage les fichiers, commet avec un message
    formaté, puis pousse vers le remote. Respecte la règle atomic commit
    (max 3 fichiers par commit).

.NOTES
    Respect BDCP : aucune requête réseau directe. Exécuté via pwsh 7.
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$RepoPath,

    [Parameter(Mandatory=$true)]
    [string[]]$Files,

    [Parameter(Mandatory=$true)]
    [string]$CommitMessage,

    [Parameter(Mandatory=$false)]
    [string]$Branch = "main",

    [Parameter(Mandatory=$false)]
    [string]$Remote = "origin"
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

Write-Output "[M3-GIT-SYNC] Démarrage — Repo: $RepoPath — UTC: $utcNow"

# --- Vérification du nombre de fichiers (max 3) ---
if ($Files.Count -gt 3) {
    Write-Output "[M3-GIT-SYNC] ERREUR : trop de fichiers ($($Files.Count) > 3). Règle atomic commit violée."
    exit 1
}

# --- Vérification du remote ---
$remoteInfo = git -C $RepoPath remote -v 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Output "[M3-GIT-SYNC] ERREUR : impossible de lister les remotes"
    exit 1
}

$remoteMatch = $remoteInfo | Where-Object { $_ -match "^$Remote\s+.*\(push\)" }
if (-not $remoteMatch) {
    Write-Output "[M3-GIT-SYNC] ERREUR : remote '$Remote' non trouvé"
    exit 1
}
Write-Output "[M3-GIT-SYNC] Remote vérifié: $Remote"

# --- Vérification de la branche ---
$currentBranch = git -C $RepoPath branch --show-current 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Output "[M3-GIT-SYNC] ERREUR : impossible de déterminer la branche courante"
    exit 1
}
Write-Output "[M3-GIT-SYNC] Branche courante: $currentBranch"

# --- Vérification de l'historique distant ---
$remoteLog = git -C $RepoPath log origin/$Branch --oneline -5 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Output "[M3-GIT-SYNC] AVERTISSEMENT : impossible de lire l'historique distant"
}

# --- Stage des fichiers ---
foreach ($file in $Files) {
    $fullPath = Join-Path $RepoPath $file
    if (-not (Test-Path -LiteralPath $fullPath)) {
        Write-Output "[M3-GIT-SYNC] ERREUR : fichier introuvable : $fullPath"
        exit 1
    }
    git -C $RepoPath add $file 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Output "[M3-GIT-SYNC] ERREUR : échec du git add sur $file"
        exit 1
    }
    Write-Output "[M3-GIT-SYNC] Stagé: $file"
}

# --- Commit ---
git -C $RepoPath commit -m "$CommitMessage" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Output "[M3-GIT-SYNC] ERREUR : échec du commit"
    exit 1
}
$commitSha = git -C $RepoPath rev-parse HEAD 2>&1
Write-Output "[M3-GIT-SYNC] Commit créé: $commitSha"

# --- Push ---
git -C $RepoPath push $Remote $Branch 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Output "[M3-GIT-SYNC] ERREUR : échec du push"
    exit 1
}
Write-Output "[M3-GIT-SYNC] Push réussi vers $Remote/$Branch"

Write-Output "[M3-GIT-SYNC] Fin — Commit: $commitSha — UTC: $utcNow"

$commitSha
exit $exitCode
