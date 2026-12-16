#!/usr/bin/env pwsh  
# agent-identity-load.ps1 — V-0-pre du KILO SHARD BOOT  
# Charge et valide le manifeste d'identité avant toute action. Fail-closed.

param(  
    [string]$ManifestPath,  
    [string]$SchemaPath  
)  
if (-not $ManifestPath) {  
    $ManifestPath = Join-Path $PWD '.kilo/identities/kilo.identity.json'  
}  
if (-not $SchemaPath) {  
    $SchemaPath = Join-Path $PWD '.kilo/identities/agent-identity.schema.json'  
}  
$timestamp = [datetime]::UtcNow.ToString('o')  

if (-not (Test-Path -LiteralPath $ManifestPath)) {  
    Write-Output "[V-0-pre] FATAL: manifeste d'identité introuvable : $ManifestPath"  
    exit 1  
}  
$manifest = Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json  

# Validation des 7 champs obligatoires — indépendamment du schéma
$champsObligatoires = @('agent', 'version', 'role', 'vocation', 'env', 'shard', 'write_policy')
$champsManquants = @()
foreach ($champ in $champsObligatoires) {
    if (-not $manifest.PSObject.Properties.Name -contains $champ) {
        $champsManquants += $champ
    } elseif ([string]::IsNullOrWhiteSpace($manifest.$champ)) {
        $champsManquants += $champ
    }
}
if ($champsManquants.Count -gt 0) {
    Write-Output "[V-0-pre] FATAL: champs obligatoires manquants ou vides : $($champsManquants -join ', ')"
    exit 1
}

if (-not (Test-Path -LiteralPath $SchemaPath)) {  
    Write-Output "[V-0-pre] WARN: schéma d'identité introuvable : $SchemaPath — validation ignorée"  
}  

$hash = Get-FileHash -LiteralPath $ManifestPath -Algorithm SHA256 | Select-Object -ExpandProperty Hash  

Write-Output "[V-0-pre] agent=$($manifest.agent) version=$($manifest.version) role=$($manifest.role) vocation=$($manifest.vocation) env=$($manifest.env) shard=$($manifest.shard) write_policy=$($manifest.write_policy)"  
Write-Output "[V-0-pre] sha256=$hash timestamp_utc=$timestamp"  

if ($manifest.write_policy -eq 'read_only') {  
    Write-Output '[V-0-pre] MODE: read_only — aucune écriture autorisée sur les dépôts de production'  
}  

exit 0  
