#!/usr/bin/env pwsh
# strate-hub-sot-check.ps1 — Lecture croisée Strate ↔ HUB ↔ SOT
# Vérifie qu'un dépôt est canonique selon known_repositories.yaml.
# Parsing YAML ligne par ligne (pas de ConvertFrom-Json sur du YAML).

param(
    [string]$RepoName,
    [string]$SotPath = "D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml"
)

if (-not $RepoName) {
    Write-Output "ERREUR: -RepoName requis (ex: gerivdb/REA)"
    exit 1
}

$timestamp = [datetime]::UtcNow.ToString("o")

if (-not (Test-Path -LiteralPath $SotPath)) {
    Write-Output "[STRATE-HUB-SOT] FATAL: SOT introuvable : $SotPath"
    exit 1
}

# Fonction: parser un sous-manifest YAML pour extraire la liste des repos
function Parse-YamlRepos {
    param([string]$YamlPath, [string]$StrateName)
    $repos = @()
    $current = @{}
    $content = Get-Content -LiteralPath $YamlPath -Raw
    $lines = $content -split "`n"
    foreach ($line in $lines) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith('#')) { continue }

        # Une ligne commençant par "- key: valeur" démarre une nouvelle entrée repo
        if ($trimmed -match '^-\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*:\s*(.*)$') {
            # Sauvegarder l'entrée précédente
            if ($current.ContainsKey('repo') -or $current.ContainsKey('name')) {
                $current['_strate'] = $StrateName
                $repos += $current
            }
            $current = @{}
            $mKey = $Matches[1]
            $mVal = $Matches[2].Trim().Trim('"').Trim("'")
            $current[$mKey] = $mVal
        }
        elseif ($line -match '^(\s+)([a-zA-Z_][a-zA-Z0-9_]*)\s*:\s*(.*)$') {
            # Champ indenté appartenant à l'entrée courante
            $mKey = $Matches[2]
            $mVal = $Matches[3].Trim().Trim('"').Trim("'")
            $current[$mKey] = $mVal
        }
    }
    # Dernière entrée
    if ($current.ContainsKey('repo') -or $current.ContainsKey('name')) {
        $current['_strate'] = $StrateName
        $repos += $current
    }
    return $repos
}

# Extraire tous les fichiers - file: du YAML principal
$sotContent = Get-Content -LiteralPath $SotPath -Raw
$sotLines = $sotContent -split "`n"
$subManifests = @()
foreach ($line in $sotLines) {
    $trimmed = $line.Trim()
    if ($trimmed -match '^-\s*file:\s*(.+)$') {
        $fv = $Matches[1].Trim().Trim('"').Trim("'")
        $subManifests += $fv
    }
}

$SotDir = Split-Path $SotPath -Parent
$entry = $null
$foundStrate = $null

foreach ($subFile in $subManifests) {
    $subFileClean = $subFile -replace '^sot/', ''
    $subFilePath = Join-Path $SotDir "sot" $subFileClean
    if (-not (Test-Path -LiteralPath $subFilePath)) {
        $subFilePath2 = Join-Path $SotDir $subFileClean
        if (Test-Path -LiteralPath $subFilePath2) { $subFilePath = $subFilePath2 }
    }
    if (-not (Test-Path -LiteralPath $subFilePath)) { continue }

    # Lire le strate depuis le sous-manifest
    $strateFromFile = $null
    $subContent = Get-Content -LiteralPath $subFilePath -Raw
    foreach ($sline in ($subContent -split "`n")) {
        $ts = $sline.Trim()
        if ($ts -match '^strate:\s*(.+)$') {
            $sval = $Matches[1].Trim().Trim('"').Trim("'")
            $strateFromFile = $sval
            break
        }
    }

    $repos = Parse-YamlRepos -YamlPath $subFilePath -StrateName $strateFromFile
    $repoShort = ($RepoName -split "/")[1]
    $found = @($repos | Where-Object { ($_.repo -eq $RepoName) -or ($_.name -eq $repoShort) -or ($_.full_name -eq $RepoName) })
    if ($found.Count -gt 0) {
        $entry = $found[0]
        $foundStrate = $strateFromFile
        if (-not $foundStrate) { $foundStrate = $entry._strate }
        break
    }
}

if (-not $entry) {
    Write-Output "[STRATE-HUB-SOT] timestamp_utc=$timestamp"
    Write-Output "[STRATE-HUB-SOT] REPO $RepoName — NON TROUVE dans la SOT"
    exit 1
}

$strate = $foundStrate
if (-not $strate) { $strate = $entry._strate }
if (-not $strate) { $strate = "inconnue" }
$status = $entry.status
if (-not $status) { $status = "inconnu" }
$role = $entry.role
if (-not $role) { $role = "inconnu" }
$doNotCreate = $entry.do_not_create
if (-not $doNotCreate) { $doNotCreate = "false" }
$localPath = $entry.local_path
if (-not $localPath) { $localPath = "non renseigné" }

Write-Output "[STRATE-HUB-SOT] timestamp_utc=$timestamp"
Write-Output "[STRATE-HUB-SOT] repo=$RepoName strate=$strate status=$status role=$role"
Write-Output "[STRATE-HUB-SOT] local_path=$localPath"
Write-Output "[STRATE-HUB-SOT] do_not_create=$doNotCreate"

# Vérifier que le chemin physique existe
if (Test-Path -LiteralPath $localPath) {
    Write-Output "[STRATE-HUB-SOT] chemin physique : EXISTE"
} else {
    Write-Output "[STRATE-HUB-SOT] chemin physique : ABSENT"
}

exit 0
