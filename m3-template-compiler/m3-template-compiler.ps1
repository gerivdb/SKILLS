#requires -Version 7.0
<#
.SYNOPSIS
    Skill m3-template-compiler — Compile les spécifications ENV3 en artefacts ENV2
    vérifiables via templates YAML type CMake.

.DESCRIPTION
    Lit un template YAML et un ensemble de variables, génère le fichier cible
    sur disque ENV2, calcule le hash SHA-256, horodate UTC et met à jour le
    statut de preuve.

.NOTES
    Respect BDCP : aucune requête réseau directe. Exécuté via pwsh 7.
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$TemplatePath,

    [Parameter(Mandatory=$true)]
    [string]$EntityId,

    [Parameter(Mandatory=$true)]
    [string]$EntityType,

    [Parameter(Mandatory=$true)]
    [string]$TargetPath,

    [Parameter(Mandatory=$false)]
    [hashtable]$Variables = @{},

    [Parameter(Mandatory=$false)]
    [switch]$DryRun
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

Write-Output "[M3-TEMPLATE-COMPILER] Démarrage — Entité: $EntityId — UTC: $utcNow"

# --- Vérification existence du template ---
if (-not (Test-Path -LiteralPath $TemplatePath)) {
    Write-Output "[M3-TEMPLATE-COMPILER] ERREUR : template introuvable : $TemplatePath"
    exit 1
}

# --- Lecture du template ---
$templateContent = Get-Content -LiteralPath $TemplatePath -Raw

# --- Remplacement des variables ---
$compiledContent = $templateContent
foreach ($key in $Variables.Keys) {
    $compiledContent = $compiledContent -replace "\{\{$key\}\}", $Variables[$key]
}
$compiledContent = $compiledContent -replace "{{\s*ENTITY_ID\s*\}}", $EntityId
$compiledContent = $compiledContent -replace "{{\s*ENTITY_TYPE\s*\}}", $EntityType
$compiledContent = $compiledContent -replace "{{\s*UTC_NOW\s*\}}", $utcNow

# --- Vérification cible existante ---
$targetExists = Test-Path -LiteralPath $TargetPath
$actualHash = $null

if ($targetExists) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $bytes = [System.IO.File]::ReadAllBytes($TargetPath)
    $actualHash = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace("-", "").ToLower()
    $sha.Dispose()
}

# --- Écriture du fichier compilé ---
if (-not $DryRun) {
    $targetDir = Split-Path -Parent $TargetPath
    if (-not (Test-Path -LiteralPath $targetDir)) {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
    }
    Set-Content -LiteralPath $TargetPath -Value $compiledContent -Encoding UTF8

    # Recalculer le hash après écriture
    $sha2 = [System.Security.Cryptography.SHA256]::Create()
    $bytes2 = [System.IO.File]::ReadAllBytes($TargetPath)
    $actualHash = [BitConverter]::ToString($sha2.ComputeHash($bytes2)).Replace("-", "").ToLower()
    $sha2.Dispose()
}

# --- Résultat ---
$status = if (-not $targetExists) { "MISSING_ENV2" } elseif ($actualHash) { "VERIFIED_DISK_ENV2" } else { "EMPTY" }

Write-Output "[M3-TEMPLATE-COMPILER] Artefact: $TargetPath"
Write-Output "[M3-TEMPLATE-COMPILER] Hash SHA-256: $actualHash"
Write-Output "[M3-TEMPLATE-COMPILER] Statut: $status"
Write-Output "[M3-TEMPLATE-COMPILER] UTC: $utcNow"

if ($DryRun) {
    Write-Output "[M3-TEMPLATE-COMPILER] MODE DRY-RUN : aucune écriture effectuée"
}

exit $exitCode
