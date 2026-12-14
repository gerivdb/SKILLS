param([string]$Repo = $PWD, [int]$ExpectedDirty = 0, [string[]]$ExpectedKeep = @("cdp-manifest-auto-fixer", "mcp-google-appscript"))

function Test-PathAbs($p) { Test-Path -LiteralPath $p }

function Get-NonEmptyLines($text) {
    $lines = @()
    foreach ($line in ($text -split "`r?`n")) {
        if ($line -match '\S') { $lines += $line }
    }
    return $lines
}

function Get-SubmoduleDirtyCount($subPath) {
    if (-not (Test-Path -LiteralPath (Join-Path $Repo $subPath))) {
        Write-Output "[POST-MORTEM] DEFER: submodule introuvable $subPath — inspection impossible"
        return $null
    }
    $subRaw = git -C "$Repo/$subPath" status --porcelain 2>$null
    $subLines = Get-NonEmptyLines $subRaw
    return $subLines.Count
}

function Get-SubmoduleStageType($subPath) {
    $typeRaw = git ls-files --stage "$subPath" 2>$null
    if (-not $typeRaw) { return $null }
    $parts = $typeRaw.Trim().Split(" ")
    if ($parts.Count -ge 1) { return $parts[0] }
    return $null
}

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $Repo

Write-Output "[POST-MORTEM] Repo: $Repo"
$OutEncoding = [Console]::OutputEncoding
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($true)

# 1. Fetch remote
git fetch origin | Out-String

# 2. Detect divergence
$ahead = [int]$(git rev-list --count origin/main..HEAD 2>$null)
$behind = [int]$(git rev-list --count HEAD..origin/main 2>$null)

if ($ahead -gt 0) {
    Write-Output "[POST-MORTEM] ALERT: $ahead commits locaux en avance sur origin/main (non pushés)"
    git log --oneline origin/main..HEAD
}
if ($behind -gt 0) {
    Write-Output "[POST-MORTEM] ALERT: $behind commits distants en avance sur main locale"
    git log --oneline HEAD..origin/main
}

# 3. Working tree dirty check (niveau parent)
$statusRaw = git status --porcelain 2>$null
$statusLines = Get-NonEmptyLines $statusRaw
$dirtyCount = $statusLines.Count

# 3b. Vérification nominative des dossiers keep attendus (submodules externes)
$keepFound = @()
$keepDetails = @{}
foreach ($k in $ExpectedKeep) {
    $match = $statusLines | Where-Object { $_ -match "^( M| M|\?\?)\s+$k" }
    if ($match) { $keepFound += $match }

    # Vérification du type gitlink (mode 160000) — anti-masquage
    $stageType = Get-SubmoduleStageType $k
    if ($stageType -ne "160000") {
        Write-Output "[POST-MORTEM] BLOCKED: $k n'est pas un gitlink submodule (type=$stageType) — angle mort détecté"
        exit 1
    }

    # Inspection récursive du contenu du submodule (Zero Blind-Spot)
    $subDirtyCount = Get-SubmoduleDirtyCount $k
    if ($subDirtyCount -eq $null) {
        Write-Output "[POST-MORTEM] STATUT: DEFER — submodule $subpath non inspectable"
        exit 2
    }
    $keepDetails[$k] = $subDirtyCount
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

# Somme du dirty interne des submodules keep
$internalSubmoduleDirty = 0
foreach ($k in $keepDetails.Keys) {
    $internalSubmoduleDirty += $keepDetails[$k]
}

# Affichage du dirty level parent uniquement si pertinent
if ($dirtyCount -gt 0 -and $realDirtyCount -gt 0) {
    Write-Output "[POST-MORTEM] ALERT: working tree sale — $dirtyCount entrées non committées (attendu $ExpectedDirty)"
    if ($keepFound.Count -gt 0) {
        Write-Output "[POST-MORTEM] INFO: dossiers keep détectés (submodules externes) :"
        $keepFound | ForEach-Object { Write-Output "  $_" }
        foreach ($k in $keepDetails.Keys) {
            Write-Output "[POST-MORTEM]   $k — $($keepDetails[$k]) fichiers internes non commités"
        }
    }
    Write-Output "[POST-MORTEM] ALERT: dirty non-keep réel :"
    $realDirtyLines | Select-Object -First 80
}
elseif ($dirtyCount -gt 0 -and $realDirtyCount -eq 0 -and $keepFound.Count -gt 0) {
    Write-Output "[POST-MORTEM] INFO: toutes les $dirtyCount entrées correspondent aux dossiers keep nominativement identifiés (baseline $ExpectedDirty)"
    foreach ($k in $keepDetails.Keys) {
        Write-Output "[POST-MORTEM]   $k — $($keepDetails[$k]) fichiers internes non commités"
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
    Write-Output "[POST-MORTEM] INFO: fichiers non trackés :"
    $untrackedLines | Select-Object -First 50
}

# 5. Stash audit
$stashesRaw = git stash list 2>$null
$stashLines = Get-NonEmptyLines $stashesRaw
if ($stashLines.Count -gt 0) {
    Write-Output "[POST-MORTEM] WARN: stashes présents — audit requis"
    $stashLines
}

# 6. Hooks integrity
$hooks = @(".githooks/pre-commit", ".githooks/pre-push")
foreach ($h in $hooks) {
    if (Test-PathAbs $h) { Write-Output "[POST-MORTEM] OK: hook $h présent" }
    else { Write-Output "[POST-MORTEM] WARN: hook $h absent" }
}

# 7. Result
if ($ahead -gt 0 -or $behind -gt 0 -or $realDirtyCount -gt 0) {
    Write-Output "[POST-MORTEM] STATUT: BLOQUÉ — nettoyer avant tout nouveau sync"
    exit 1
}
elseif ($dirtyCount -gt 0 -and $realDirtyCount -eq 0 -and $keepFound.Count -gt 0) {
    $totalInternal = 0
    foreach ($v in $keepDetails.Values) { $totalInternal += $v }
    Write-Output "[POST-MORTEM] STATUT: PASS_WITH_EXCEPTIONS ($($keepFound.Count) known keep — $totalInternal fichiers internes submodules non commités, documentés)"
    exit 0
}
else {
    Write-Output "[POST-MORTEM] STATUT: OK — repo synchronisé, working tree propre"
    exit 0
}
