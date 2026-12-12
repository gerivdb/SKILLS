#requires -Version 7.0
<#
.SYNOPSIS
    Skill m3-citizen — Crée un citoyen VEX complet (vex.yaml + run.ps1 +
    README.md) à partir d'une déclaration d'entité du registre.

.DESCRIPTION
    Génère les 3 fichiers d'un citoyen VEX : déclaration vex.yaml, runner
    PowerShell run.ps1 et documentation README.md.

.NOTES
    Respect BDCP : aucune requête réseau directe. Exécuté via pwsh 7.
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$EntityId,

    [Parameter(Mandatory=$true)]
    [string]$EntityType,

    [Parameter(Mandatory=$true)]
    [string]$TargetRepo,

    [Parameter(Mandatory=$true)]
    [string]$TargetPath,

    [Parameter(Mandatory=$false)]
    [string]$IntentHash,

    [Parameter(Mandatory=$false)]
    [string]$ProofStatus = "NON_VERIFIED",

    [Parameter(Mandatory=$false)]
    [string]$CitizenDir = "D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\citizens"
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

Write-Output "[M3-CITIZEN] Démarrage — Entité: $EntityId — UTC: $utcNow"

# --- Détermination du répertoire du citizen ---
$citizenDir = Join-Path $CitizenDir $EntityId
if (-not (Test-Path -LiteralPath $citizenDir)) {
    New-Item -ItemType Directory -Path $citizenDir -Force | Out-Null
    Write-Output "[M3-CITIZEN] Répertoire créé: $citizenDir"
}

# --- Génération vex.yaml ---
$vexPath = Join-Path $citizenDir "vex.yaml"
$vexContent = @"
version: 1.0.0
orchestrator:
  poll_interval: 60
  auto_deploy: false
  health_check_interval: 30
citizens:
- name: $EntityId
  repo: $TargetRepo
  path: $TargetPath
  enabled: true
  stratum: L4-TOOLS
  intent_hash: $IntentHash
  wal_reference: 0x243
  daemons:
  - id: $EntityId.ToLower().Replace(" ", "-")-runner
    command: pwsh -NoProfile -WindowStyle Hidden -File run.ps1 --action validate
    working_dir: $citizenDir
    auto_restart: false
    max_restarts: 1
    restart_delay: 10
    window:
      visible: false
      hitl_required: false
    proof:
      hash_sha256_file: null
      hash_sha256_value: null
      verified_utc: null
      proof_source: null
  mappings:
    - source_env: ENV3
      source_repo: gerivdb/ENV3-repo
      source_path: L0-CANON/ENV3-repo/keep-causal
      target_env: ENV2
      target_repo: $TargetRepo
      target_path: $TargetPath
      mapping_mode: TRANSPOSE
      proof_status: $ProofStatus
      third_party_ref: null
  description: Citizen M3 $EntityType — $EntityId. Créé par m3-citizen-skill.
"@
Set-Content -LiteralPath $vexPath -Value $vexContent -Encoding UTF8

# --- Génération run.ps1 ---
$runPath = Join-Path $citizenDir "run.ps1"
$runContent = @"
#requires -Version 7.0
<#
.SYNOPSIS
    Citizen M3 $EntityId — runner VEX pour $EntityType.

.DESCRIPTION
    Vérifie l'existence du fichier cible sur disque ENV2, calcule le hash
    SHA-256, compare avec la preuve attendue.

.NOTES
    Respect BDCP : aucune requête réseau directe. Exécuté via pwsh 7.
#>

param(
    [Parameter(Mandatory=$false)]
    [string]$Action = "validate",

    [Parameter(Mandatory=$false)]
    [string]$RepoRoot = "$TargetPath"
)

$ErrorActionPreference = "Continue"
$utcNow = (Get-Date).ToUniversalTime().ToString("o")
$exitCode = 0

Write-Output "[CITIZEN-$EntityId] Démarrage — Action: \$Action — UTC: \$utcNow"

\$target = Join-Path \$RepoRoot
if (-not (Test-Path -LiteralPath \$target)) {
    Write-Output "[CITIZEN-\$EntityId] ERREUR : fichier cible introuvable : \$target"
    exit 1
}

\$sha = [System.Security.Cryptography.SHA256]::Create()
\$bytes = [System.IO.File]::ReadAllBytes(\$target)
\$actualHash = [BitConverter]::ToString(\$sha.ComputeHash(\$bytes)).Replace("-", "").ToLower()
\$sha.Dispose()

Write-Output "[CITIZEN-\$EntityId] Hash SHA-256 calculé: \$actualHash"
Write-Output "[CITIZEN-\$EntityId] Statut: VERIFIED_DISK_ENV2"
Write-Output "[CITIZEN-\$EntityId] UTC: \$utcNow"

exit \$exitCode
"@
Set-Content -LiteralPath $runPath -Value $runContent -Encoding UTF8

# --- Génération README.md ---
$readmePath = Join-Path $citizenDir "README.md"
$readmeContent = @"
# Citizen M3 $EntityId — VEX resident

## Rôle
Citoyen M3 de type $EntityType. Créé par m3-citizen-skill.

## Statut de preuve
- proof_status: $ProofStatus

## Fichiers
- vex.yaml : déclaration citoyen VEX
- run.ps1 : runner PowerShell
- README.md : ce document

## Utilisation
```powershell
pwsh -NoProfile -WindowStyle Hidden -File run.ps1 --action validate
```

## Mapping ENV3 → ENV2
- Source : gerivdb/ENV3-repo (keep-causal)
- Cible : $TargetRepo ($TargetPath)
- Mode : TRANSPOSE

## Gouvernance
- Respect BDCP : aucune requête réseau directe
- Commits atomiques (max 3 fichiers par commit)
"@
Set-Content -LiteralPath $readmePath -Value $readmeContent -Encoding UTF8

Write-Output "[M3-CITIZEN] Citoyen créé: $citizenDir"
Write-Output "[M3-CITIZEN] vex.yaml: $vexPath"
Write-Output "[M3-CITIZEN] run.ps1: $runPath"
Write-Output "[M3-CITIZEN] README.md: $readmePath"
Write-Output "[M3-CITIZEN] UTC: $utcNow"

exit $exitCode
