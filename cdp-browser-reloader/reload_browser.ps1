#!/usr/bin/env pwsh
# -*- coding: utf-8 -*-
# reload_browser.ps1 — Relance Chromium Profil 2 avec extensions chargees
# Utilise WMI pour detacher le processus du Job Object Windows

param(
    [string[]]$Extensions = @(),
    [string]$Output = "reload_log.yaml"
)

$port = 9222
$cdpUrl = "http://127.0.0.1:$port"
$chromeExe = "C:\Users\GG\AppData\Local\Chromium\Application\chrome.exe"
$userData = "C:\Users\GG\AppData\Local\Chromium\User Data"
$profileDir = "Profile 2"
$profilePath = Join-Path $userData $profileDir

function Write-Timestamp {
    return (Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ")
}

# 1. Arreter les processus Chromium existants
Write-Host "[1/6] Arret des processus Chromium existants..."
Get-Process -Name "chrome" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 1500

# 2. Purger les verrous LOCK orphelins (taille 0)
Write-Host "[2/6] Purge des verrous LOCK orphelins..."
if (Test-Path $profilePath) {
    $orphanLocks = Get-ChildItem -Path $profilePath -Recurse -Filter "LOCK" -ErrorAction SilentlyContinue | Where-Object { $_.Length -eq 0 }
    if ($orphanLocks) {
        foreach ($l in $orphanLocks) {
            Remove-Item -LiteralPath $l.FullName -Force -ErrorAction SilentlyContinue
        }
        Write-Host "[INFO] Purge de $($orphanLocks.Count) verrous LOCK orphelins."
    }
}

# 3. Reparer Preferences (exit_type = Normal)
Write-Host "[3/6] Reparation des Preferences..."
$prefsFile = Join-Path $profilePath "Preferences"
if (Test-Path $prefsFile) {
    try {
        $json = Get-Content -LiteralPath $prefsFile -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($json.profile.exit_type -eq "Crashed") {
            $json.profile.exit_type = "Normal"
            $json | ConvertTo-Json -Depth 100 -Compress | Set-Content -LiteralPath $prefsFile -Encoding UTF8
            Write-Host "[INFO] Preferences reparé : exit_type = Normal."
        }
    } catch {}
}

# 4. Construire l'argument --load-extension
$loadExtArg = ""
if ($Extensions.Count -gt 0) {
    $loadExtArg = $Extensions -join ","
    Write-Host "[INFO] Extensions a charger: $loadExtArg"
}

# 5. Lancement detache via WMI
Write-Host "[4/6] Lancement de Chromium Profil 2..."
$cmdLine = "`"$chromeExe`" --user-data-dir=`"$userData`" --profile-directory=`"$profileDir`" --remote-debugging-port=$port --remote-allow-origins=*"
if ($loadExtArg) {
    $cmdLine += " --load-extension=$loadExtArg"
}

$wmi = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmdLine }
if ($wmi.ReturnValue -ne 0) {
    Write-Error "[ERREUR] Echec du lancement WMI (code $($wmi.ReturnValue))."
    exit 1
}
$pid = $wmi.ProcessId
Write-Host "[INFO] Processus Chromium demarre (PID $pid)."

# 6. Attente active du socket CDP
Write-Host "[5/6] Attente du socket CDP..."
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Milliseconds 500
    try {
        $v = Invoke-RestMethod -Uri "$cdpUrl/json/version" -TimeoutSec 1 -ErrorAction Stop
        if ($v.Browser) {
            $ready = $true
            Write-Host "[SUCCES] Chromium operationnel sur le port $port ($($v.Browser))."
            break
        }
    } catch {}
}

if (-not $ready) {
    Write-Error "[ERREUR] Le port $port n'a pas repondu dans les 15 secondes."
    exit 1
}

# 7. Rapport de sortie
$utc = (Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ")
$reloadHash = ""
# Hash simple basé sur le contenu du rapport
$reportContent = "pid=$pid;extensions=$loadExtArg;port=$port;utc=$utc"
$reloadHash = [System.Security.Cryptography.SHA256]::Create().ComputeHash([System.Text.Encoding]::UTF8.GetBytes($reportContent)) | ForEach-Object { $_.ToString("x2") } -join ""

$result = @{
    reload_id = "reload_" + (Get-Random).ToString("X8")
    pid = $pid
    extensions_chargees = $loadExtArg
    cdp_port = $port
    statut = "reloaded"
    hash_sha256 = $reloadHash
    utc_extraction = $utc
}

# Ecriture YAML simple
$lines = @()
$result.GetEnumerator() | ForEach-Object { $lines += "$($_.Name): '$($_.Value)'" }
$lines | Set-Content -Path $Output -Encoding UTF8

Write-Host "[6/6] Reload termine. Rapport ecrit dans $Output"
Write-Host "  pid: $pid"
Write-Host "  extensions: $loadExtArg"
Write-Host "  hash_sha256: $reloadHash"
exit 0
