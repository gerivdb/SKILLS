<#  Skill Pointeur Orphan Cleaner — check.ps1  #>
# Vérifie et répare les pointeurs orphelins dans un répertoire donné.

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
$orphanDetector = Join-Path $repoRoot "engines/pointeur-orphan-detector.py"
$repairEngine = Join-Path $repoRoot "engines/pointeur-repair-engine.py"

Write-Host "[BDCP-GUARDIAN-ORPHAN] Scan du répertoire: $Directory" -ForegroundColor Cyan

$orphans = & python $orphanDetector $Directory | ConvertFrom-Json

if ($orphans.Count -eq 0) {
    Write-Host "[BDCP-GUARDIAN-ORPHAN] Aucun orphelin trouvé." -ForegroundColor Green
    exit 0
}

Write-Host "[BDCP-GUARDIAN-ORPHAN] $($orphans.Count) orphelin(s) trouvé(s)." -ForegroundColor Yellow

foreach ($orphan in $orphans) {
    Write-Host "  - $($orphan.pointer_id): $($orphan.target) -> $($orphan.target_path)" -ForegroundColor Yellow
    # Tenter la réparation avec aucune substitution (marquer comme stale)
    & python $repairEngine -PointerId $orphan.pointer_id --Target $orphan.target --RepairAction mark_stale --Actor $Actor
}

Write-Host "[BDCP-GUARDIAN-ORPHAN] Réparation terminée." -ForegroundColor Green
exit 0
