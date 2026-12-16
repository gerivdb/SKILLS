#!/usr/bin/env pwsh  
# bounded-search.ps1 — Recherche bornée anti-ratissage  
# Parcours récursif par strate, saute les dossiers exclus pendant la traversée.  
# Marqueurs exacts (préfixe de nom de fichier).

param(  
    [string[]]$Strates = @("L0-CANON", "L1-INFRA", "L2-PLATFORM", "L3-CITIZENS", "L4-TOOLS", "L5-ARCHIVE", "L6-WORK"),  
    [string]$Marker,  
    [string]$Root = "D:\DO\WEB\TOOLS"  
)  
if (-not $Marker) {  
    Write-Output 'ERREUR: -Marker requis (ex: inject_rea, rea_causal, apprentissage_rea)'  
    exit 1  
}  

$timestamp = [datetime]::UtcNow.ToString('o')  
$results = @()  
$excludedDirs = @('.git', '__pycache__', '.zig-cache', 'node_modules', '.pytest_cache', '.vscode', '.kilo')  
$RootPrefix = $Root  
if ($RootPrefix -like '*\') { $RootPrefix = $RootPrefix.Substring(0, $RootPrefix.Length - 1) }

Write-Output "[BOUNDED] timestamp_utc=$timestamp marker=$Marker root=$Root"  
Write-Output "[BOUNDED] exclusions=$($excludedDirs -join ', ')"  

function Walk-Bounded {
    param([string]$Path, [string]$Strate, [string]$Marker, [string[]]$ExcludedDirs)
    $localResults = @()
    try {
        $items = Get-ChildItem -LiteralPath $Path -ErrorAction SilentlyContinue
        foreach ($item in $items) {
            if ($item.PSIsContainer) {
                if ($ExcludedDirs -contains $item.Name) { continue }
                $localResults += Walk-Bounded -Path $item.FullName -Strate $Strate -Marker $Marker -ExcludedDirs $ExcludedDirs
            } else {
                if ($item.Name -like "$Marker*") {
                    $localResults += @{ strate = $Strate; path = $item.FullName }
                }
            }
        }
    } catch {
        # Ignorer erreurs d'accès
    }
    return $localResults
}

foreach ($strat in $Strates) {  
    $stratPath = Join-Path $Root $strat  
    if (-not (Test-Path -LiteralPath $stratPath)) {  
        Write-Output "[BOUNDED] STRATE $strat — ABSENTE (exclue)"  
        continue  
    }  
    $stratResults = Walk-Bounded -Path $stratPath -Strate $strat -Marker $Marker -ExcludedDirs $excludedDirs
    foreach ($r in $stratResults) {
        $rel = $r.path
        if ($rel -like "$RootPrefix*") { $rel = $rel.Substring($RootPrefix.Length).TrimStart('\') }
        $results += @{ strate = $r.strate; path = $r.path; relative = $rel }
    }
}

Write-Output "[BOUNDED] resultats_trouvés=$($results.Count)"  
foreach ($r in $results) {  
    Write-Output "[BOUNDED] strate=$($r.strate) path=$($r.path)"  
}  

if ($results.Count -eq 0) {  
    Write-Output "[BOUNDED] AUCUN résultat pour le marqueur '$Marker'"  
    exit 0  
}  

exit 0  
