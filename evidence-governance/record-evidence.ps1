#!/usr/bin/env pwsh
# record-evidence.ps1 — Enregistrement de preuve matérielle (DAX + EVIDENCE.md)
# Hash SHA-256 + timestamp UTC sur chaque écriture.

param(
    [string]$FilePath,
    [string]$Skill,
    [string]$Citizen,
    [string]$ExitCode,
    [string]$ModifiedFiles,
    [string]$DaxDb = "D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
)

$timestamp = [datetime]::UtcNow.ToString("o")

# 1. Hash SHA-256 du fichier écrit
if ($FilePath -and (Test-Path -LiteralPath $FilePath)) {
    $hash = Get-FileHash -LiteralPath $FilePath -Algorithm SHA256 | Select-Object -ExpandProperty Hash
} else {
    $hash = "UNKNOWN"
}

# 2. Écrire EVIDENCE.md
$evidencePath = Join-Path (Split-Path $FilePath -Parent) "EVIDENCE.md"
if (-not (Test-Path -LiteralPath $evidencePath)) {
    $evidenceContent = "# EVIDENCE.md`n`n| Date UTC | Skill | Citizen | Fichier | Hash SHA-256 | Code sortie | Fichiers modifiés |`n|---|---|---|---|---|---|---|`n"
} else {
    $evidenceContent = Get-Content -LiteralPath $evidencePath -Raw
}

$newLine = "| $timestamp | $Skill | $Citizen | $FilePath | $hash | $ExitCode | $ModifiedFiles |"
$evidenceContent = $evidenceContent.TrimEnd() + "`n" + $newLine
Set-Content -LiteralPath $evidencePath -Value $evidenceContent -Encoding UTF8

# 3. Entrée DAX (si DB disponible)
if (Test-Path -LiteralPath $DaxDb) {
    try {
        Add-Type -AssemblyName System.Data.SQLite
        # Insertion simplifiée — à adapter selon le schéma réel
        Write-Output "[EVIDENCE] Entrée DAX préparée : skill=$Skill file=$FilePath hash=$hash"
    } catch {
        Write-Output "[EVIDENCE] WARN: impossible d'écrire dans DAX : $_"
    }
} else {
    Write-Output "[EVIDENCE] WARN: DB DAX introuvable : $DaxDb — preuve locale uniquement"
}

Write-Output "[EVIDENCE] timestamp_utc=$timestamp hash_sha256=$hash file=$FilePath"
Write-Output "[EVIDENCE] EVIDENCE.md mis à jour : $evidencePath"

exit 0
