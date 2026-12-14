param([string]$Repo = $PWD, [int]$ExpectedDirty = 0, [string[]]$ExpectedKeep = @("cdp-manifest-auto-fixer", "mcp-google-appscript"))

function Test-PathAbs($p) { Test-Path -LiteralPath $p }

function Get-NonEmptyLines($text) {
    $lines = @()
    foreach ($line in ($text -split "`r?`n")) {
        if ($line -match '\S') { $lines += $line }
    }
    return $lines
}

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $Repo

Write-Output "[POST-MORREM] Repo: $Repo"
$OutEncoding = [Console]::OutputEncoding
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($true)

# 1. Fetch remote
git fetch origin | Out-String

# 2. Detect divergence
$ahead = [int]$(git rev-list --count origin/main..HEAD 2>$null)
$behind = [int]$(git rev-list --count HEAD..origin/main 2>$null)

if ($ahead -gt 0) {
    Write-Output "[POST-MORREM] ALERT: $ahead commits locaux en avance sur origin/main (non pushés)"
    git log --oneline origin/main..HEAD
}
if ($behind -gt 0) {
    Write-Output "[POST-MORREM] ALERT: $behind commits distants en avance sur main locale"
    git log --oneline HEAD..origin/main
}

# 3. Working tree dirty check
$statusRaw = git status --porcelain 2>$null
$statusLines = Get-NonEmptyLines $statusRaw
$dirtyCount = $statusLines.Count

# 3b. Vérification nominative des dossiers keep attendus (submodules externes)
$keepFound = @()
foreach ($k in $ExpectedKeep) {
    $match = $statusLines | Where-Object { $_ -match "^( M| M|\?\?)\s+$k" }
    if ($match) { $keepFound += $match }
}

# Calcul du dirty "réel" en excluant les dossiers keep nominativement identifiés
$realDirtyLines = @()
foreach ($line in $statusLines) {
    $isKeep = $false
    foreach ($k in $ExpectedKeep) {
        if ($line -match "^( M| M|\?\?)\s+$k") { $isKeep = $true }
    }
    if (-not $isKeep) { $realDirtyLines += $line }
}
$realDirtyCount = $realDirtyLines.Count

if ($dirtyCount -gt 0) {
    Write-Output "[POST-MORREM] ALERT: working tree sale — $dirtyCount entrées non committées (attendu $ExpectedDirty)"
    if ($keepFound.Count -gt 0) {
        Write-Output "[POST-MORREM] INFO: dossiers keep détectés (submodules externes) :"
        $keepFound | ForEach-Object { Write-Output "  $_" }
    }
    if ($realDirtyLines.Count -gt 0) {
        Write-Output "[POST-MORREM] ALERT: dirty non-keep réel :"
        $realDirtyLines | Select-Object -First 80
    }
    if ($dirtyCount -ne $ExpectedDirty) {
        Write-Output "[POST-MORREM] ERREUR: nombre d'entrées non committées différent de l'attendu ($ExpectedDirty)"
    }
}

# 4. Untracked qualified files scan (hors dossiers keep)
$untrackedRaw = git ls-files --others --exclude-standard 2>$null
$untrackedLines = Get-NonEmptyLines $untrackedRaw | Where-Object {
    $isKeep = $false
    foreach ($k in $ExpectedKeep) { if ($_ -match "^$k") { $isKeep = $true } }
    -not $isKeep
}
if ($untrackedLines.Count -gt 0) {
    Write-Output "[POST-MORREM] INFO: fichiers non trackés :"
    $untrackedLines | Select-Object -First 50
}

# 5. Stash audit
$stashesRaw = git stash list 2>$null
$stashLines = Get-NonEmptyLines $stashesRaw
if ($stashLines.Count -gt 0) {
    Write-Output "[POST-MORREM] WARN: stashes présents — audit requis"
    $stashLines
}

# 6. Hooks integrity
$hooks = @(".githooks/pre-commit", ".githooks/pre-push")
foreach ($h in $hooks) {
    if (Test-PathAbs $h) { Write-Output "[POST-MORREM] OK: hook $h présent" }
    else { Write-Output "[POST-MORREM] WARN: hook $h absent" }
}

# 7. Result
$blocked = $false
if ($ahead -gt 0 -or $behind -gt 0 -or $realDirtyCount -gt 0) {
    $blocked = $true
    if ($dirtyCount -gt 0 -and $realDirtyCount -eq 0 -and $keepFound.Count -gt 0) {
        Write-Output "[POST-MORREM] STATUT: PASS ($($keepFound.Count) known keep — submodules externes documentés)"
    } else {
        Write-Output "[POST-MORREM] STATUT: BLOQUÉ — nettoyer avant tout nouveau sync"
    }
}
else {
    Write-Output "[POST-MORREM] STATUT: OK — repo synchronisé, working tree propre"
}

if ($blocked) { exit 1 } else { exit 0 }
