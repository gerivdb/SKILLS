#!/usr/bin/env pwsh
# Wrapper PowerShell: verifie le port CDP 9222, relance Chrome si necessaire, puis invoque dax_cdp_send.py

$CDP_PORT = 9222
$CHROME_EXE = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$CHROME_USER_DATA = "$env:LOCALAPPDATA\Google\Chrome\User Data"
$CHROME_PROFILE = "Profile 2"

Write-Output "[dax_cdp_ensure] Verification du port CDP $CDP_PORT..."

function Test-CdpPort {
    try {
        $response = Invoke-WebRequest -Uri "http://127.0.0.1:$CDP_PORT/json/list" -TimeoutSec 5 -ErrorAction Stop
        return $true
    } catch {
        return $false
    }
}

if (-not (Test-CdpPort)) {
    Write-Output "[dax_cdp_ensure] Port CDP inaccessible, relancement de Chrome avec le Profil 2..."
    Start-Process -FilePath $CHROME_EXE -ArgumentList @("--remote-debugging-port=$CDP_PORT", "--user-data-dir=$CHROME_USER_DATA", "--profile-directory=$CHROME_PROFILE", "--remote-allow-origins=*") -WindowStyle Hidden
    Start-Sleep -Seconds 5
    
    if (-not (Test-CdpPort)) {
        Write-Output "[dax_cdp_ensure] ERREUR: le port CDP reste inaccessible apres relancement de Chrome."
        exit 1
    }
}

Write-Output "[dax_cdp_ensure] Port CDP accessible. Execution de dax_cdp_send.py..."
python "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-send\dax_cdp_send.py" $args
