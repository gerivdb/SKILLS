# prune_worktrees.ps1
# Agent Worktree Pruner - Nettoyage et GC des worktrees Git orphelins
# Conforme à la règle agent-worktree-pruner (intent_hash: 0xAGENT_WORKTREE_PRUNER_20261025)

$ErrorActionPreference = "Stop"
$Script:RepoRoot = Resolve-Path "."
$Script:AgentManagerJson = Join-Path $Script:RepoRoot ".kilo\agent-manager.json"
$Script:MaxAgeHours = 48
$Script:MaxWorktrees = 10
$Script:Errors = @()
$Script:Pruned = @()
$Script:Kept = @()
$Script:BranchesDeleted = @()

function Write-Log([string]$message) {
    $ts = Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ"
    Write-Output "[$ts] $message"
}

function Test-IsMergedBranch([string]$branchName, [string]$defaultBranch) {
    if ($branchName -eq $defaultBranch) { return $false }
    try {
        $merged = git branch --merged "origin/$defaultBranch" 2>$null | ForEach-Object { $_.Trim() -replace '^\*', '' -replace '\s+', '' }
        return $merged -contains $branchName
    } catch {
        $Script:Errors += "Impossible de vérifier la merge de $branchName : $_"
        return $false
    }
}

function Test-WorktreeStale([string]$worktreePath) {
    try {
        $lastCommit = git -C $worktreePath log -1 --format=%ct 2>$null
        if (-not $lastCommit) { return $true }
        $lastCommitDt = [DateTimeOffset]::FromUnixTimeSeconds([int64]$lastCommit).UtcDateTime
        $age = (Get-Date).ToUniversalTime() - $lastCommitDt
        return $age.TotalHours -gt $Script:MaxAgeHours
    } catch {
        $Script:Errors += "Impossible de vérifier l'âge du worktree $worktreePath : $_"
        return $false
    }
}

function Save-UncommittedDiffs([string]$worktreePath, [string]$branchName) {
    $diffPath = Join-Path $Script:RepoRoot ".kilo\pruned_diffs"
    if (-not (Test-Path $diffPath)) { New-Item -ItemType Directory -Path $diffPath | Out-Null }
    $safeName = $branchName -replace '[^a-zA-Z0-9_-]', '_'
    $patchFile = Join-Path $diffPath "${safeName}_$(Get-Date -Format 'yyyyMMddTHHmmssZ').patch"
    try {
        git -C $worktreePath diff HEAD > $patchFile 2>$null
        git -C $worktreePath diff --cached HEAD >> $patchFile 2>$null
        Write-Log "Diffs non committés sauvegardés dans $patchFile"
        return $true
    } catch {
        $Script:Errors += "Échec de sauvegarde des diffs pour $branchName : $_"
        return $false
    }
}

function Prune-Worktree([string]$worktreePath, [string]$branchName) {
    Write-Log "Suppression du worktree $worktreePath (branche: $branchName)"
    Save-UncommittedDiffs -worktreePath $worktreePath -branchName $branchName | Out-Null
    try {
        git worktree remove $worktreePath --force 2>$null | Out-Null
        git branch -d $branchName 2>$null | Out-Null
        $Script:Pruned += $worktreePath
        $Script:BranchesDeleted += $branchName
        Write-Log "Worktree supprimé avec succès : $worktreePath"
    } catch {
        $Script:Errors += "Échec de suppression du worktree $worktreePath : $_"
    }
}

function Reconcile-AgentManagerJson([string[]]$removedPaths) {
    if (-not (Test-Path $Script:AgentManagerJson)) {
        Write-Log "agent-manager.json introuvable, pas de réconciliation."
        return
    }
    $content = Get-Content -LiteralPath $Script:AgentManagerJson -Raw | ConvertFrom-Json
    if ($null -eq $content.worktrees) { $content.worktrees = @{} }
    foreach ($path in $removedPaths) {
        $key = $path
        if ($content.worktrees.PSObject.Properties.Name -contains $key) {
            $content.worktrees.PSObject.Properties.Remove($key) | Out-Null
        }
    }
    # Nettoyer les sessions rattachées aux worktrees supprimés
    if ($null -ne $content.sessions) {
        $sessionsToRemove = @()
        foreach ($sid in $content.sessions.PSObject.Properties.Name) {
            $sess = $content.sessions.$sid
            if ($null -ne $sess.worktreeId -and $removedPaths -contains $sess.worktreeId) {
                $sessionsToRemove += $sid
            }
        }
        foreach ($sid in $sessionsToRemove) {
            $content.sessions.PSObject.Properties.Remove($sid) | Out-Null
        }
    }
    $json = $content | ConvertTo-Json -Depth 10
    Set-Content -LiteralPath $Script:AgentManagerJson -Value $json -Encoding UTF8
    Write-Log "agent-manager.json réconcilié."
}

# === EXÉCUTION PRINCIPALE ===
Write-Log "=== Démarrage du prunage des worktrees ==="

# 1. Lister les worktrees
$worktrees = git worktree list 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Log "Échec de git worktree list. Arrêt."
    exit 1
}

$lines = $worktrees | Where-Object { $_ -match '\S' }
Write-Log "$($lines.Count) worktree(s) détecté(s)."

# 2. Déterminer la branche par défaut
$prevEAP = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$defaultBranch = git symbolic-ref refs/remotes/origin/HEAD 2>$null | ForEach-Object { $_.Split('/') | Select-Object -Last 1 }
$ErrorActionPreference = $prevEAP
if (-not $defaultBranch) { $defaultBranch = "main" }
Write-Log "Branche par défaut : $defaultBranch"

# 3. Analyser chaque worktree
$removedPaths = @()
foreach ($line in $lines) {
    $parts = $line -split '\s+'
    if ($parts.Count -lt 2) { continue }
    $wtPath = $parts[0]
    $wtBranch = if ($parts.Count -ge 3) { $parts[2] -replace '\[', '' -replace '\]', '' } else { "" }

    # Ignorer le worktree principal (racine du repo)
    if ($wtPath -eq $Script:RepoRoot) {
        $Script:Kept += $wtPath
        continue
    }

    $isMerged = Test-IsMergedBranch -branchName $wtBranch -defaultBranch $defaultBranch
    $isStale = Test-WorktreeStale -worktreePath $wtPath

    if ($isMerged -and $isStale) {
        Prune-Worktree -worktreePath $wtPath -branchName $wtBranch
        $removedPaths += $wtPath
    } else {
        $Script:Kept += $wtPath
    }
}

# 4. Vérifier le seuil maximal
$keptCount = $Script:Kept.Count
if ($keptCount -gt $Script:MaxWorktrees) {
    Write-Log "ATTENTION : $keptCount worktrees actifs dépassent le seuil de $Script:MaxWorktrees."
}

# 5. Réconcilier agent-manager.json
if ($removedPaths.Count -gt 0) {
    Reconcile-AgentManagerJson -removedPaths $removedPaths
}

# 6. Rapport final
Write-Log "=== Rapport de prunage ==="
Write-Log "worktrees_total : $($lines.Count)"
Write-Log "worktrees_pruned : $($Script:Pruned.Count)"
Write-Log "worktrees_kept : $keptCount"
Write-Log "branches_deleted : $($Script:BranchesDeleted.Count)"
if ($Script:Errors.Count -gt 0) {
    Write-Log "ERREURS :"
    $Script:Errors | ForEach-Object { Write-Log "  - $_" }
    exit 1
}
exit 0