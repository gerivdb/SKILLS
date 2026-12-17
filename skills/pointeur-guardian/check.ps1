<#  Skill Pointeur Guardian — check.ps1  #>
# Vérifie si une opération BDCP est autorisée sur une branche donnée.
# Retourne le niveau de risque et la décision (autorisé/refusé/overridé).

param(
    [Parameter(Mandatory=$true)]
    [string]$Branch,

    [Parameter(Mandatory=$true)]
    [string]$Operation,

    [Parameter(Mandatory=$false)]
    [string]$Actor = "system",

    [Parameter(Mandatory=$false)]
    [switch]$Override,

    [Parameter(Mandatory=$false)]
    [string]$OverrideReason = ""
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$skillsDir = Split-Path -Parent $scriptDir
$skillsRoot = Split-Path -Parent $skillsDir
$repoRoot = Split-Path -Parent $skillsDir  # SKILLS/
$rhaiEngine = Join-Path $repoRoot "engines/bdcp-risk-engine.py"
$auditEngine = Join-Path $repoRoot "engines/bdcp-audit-engine.py"

Write-Host "[BDCP-GUARDIAN] Branche: $Branch | Opération: $Operation" -ForegroundColor Cyan

# 1. Vérifier la liste blanche (feat/* → autorisé sans clapet)
if ($Branch -match "^feat/") {
    Write-Host "[BDCP-GUARDIAN] Branche feat/* détectée → ZONE VERTE, autorisé sans clapet." -ForegroundColor Green
    & python $auditEngine --actor $Actor --operation $Operation --branch $Branch --risk-level vert --decision autorise --reason "Liste blanche feat/*"
    exit 0
}

# 2. Appeler l'engine de risque pour déterminer le niveau
$riskOutput = & python $rhaiEngine $Branch $Operation
$riskLevel = ($riskOutput | Select-String "risk_level=" | ForEach-Object { $_.ToString().Split("=")[-1].Trim() })

Write-Host "[BDCP-GUARDIAN] Niveau de risque: $riskLevel" -ForegroundColor Cyan

if ($riskLevel -eq "vert") {
    Write-Host "[BDCP-GUARDIAN] Autorisé sans clapet (niveau vert)." -ForegroundColor Green
    & python $auditEngine --actor $Actor --operation $Operation --branch $Branch --risk-level vert --decision autorise --reason "Engine de risque: vert"
    exit 0
}

if ($riskLevel -eq "jaune") {
    Write-Host "[BDCP-GUARDIAN] Revue asynchrone requise (niveau jaune), pas de blocage synchro." -ForegroundColor Yellow
    & python $auditEngine --actor $Actor --operation $Operation --branch $Branch --risk-level jaune --decision autorise --reason "Engine de risque: jaune, revue asynchrone"
    exit 0
}

if ($riskLevel -eq "rouge") {
    if ($Override) {
        Write-Host "[BDCP-GUARDIAN] OVERRIDE d'urgence demandé pour opération rouge." -ForegroundColor Red
        & python $auditEngine --actor $Actor --operation $Operation --branch $Branch --risk-level rouge --decision override --reason $OverrideReason
        Write-Host "[BDCP-GUARDIAN] Override enregistré. Ticket de revue dans les 24h." -ForegroundColor Red
        exit 0
    } else {
        Write-Host "[BDCP-GUARDIAN] OPÉRATION BLOQUÉE (niveau rouge). Clapet BDCP requis." -ForegroundColor Red
        Write-Host "[BDCP-GUARDIAN] Mots-clés pour ouvrir le clapet : 'ouvre le clapet', 'passe en FREE', 'désactive BDCP'." -ForegroundColor Red
        & python $auditEngine --actor $Actor --operation $Operation --branch $Branch --risk-level rouge --decision refuse --reason "Clapet BDCP requis, mots-clés non prononcés"
        exit 1
    }
}

Write-Host "[BDCP-GUARDIAN] Niveau de risque inconnu, blocage par défaut." -ForegroundColor Red
exit 1
