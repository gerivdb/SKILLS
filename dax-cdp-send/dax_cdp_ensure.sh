#!/usr/bin/env bash
# Wrapper: verifie le port CDP 9222, relance Chrome si necessaire, puis invoque dax_cdp_send.py
set -e

CDP_PORT=9222
CHROME_EXE="C:\Program Files\Google\Chrome\Application\chrome.exe"
CHROME_USER_DATA="%LOCALAPPDATA%\Google\Chrome\User Data"
CHROME_PROFILE="Profile 2"

echo "[dax_cdp_ensure] Verification du port CDP $CDP_PORT..."
if ! python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$CDP_PORT/json/list', timeout=3).read()" 2>/dev/null; then
    echo "[dax_cdp_ensure] Port CDP inaccessible, relancement de Chrome avec le Profil 2..."
    powershell -Command "Start-Process '$CHROME_EXE' -ArgumentList '--remote-debugging-port=$CDP_PORT', '--user-data-dir=$CHROME_USER_DATA', '--profile-directory=$CHROME_PROFILE', '--remote-allow-origins=*' -Wait:\$false"
    sleep 5
    echo "[dax_cdp_ensure] Nouvelle verification du port CDP..."
    if ! python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$CDP_PORT/json/list', timeout=5).read()" 2>/dev/null; then
        echo "[dax_cdp_ensure] ERREUR: le port CDP reste inaccessible apres relancement de Chrome."
        exit 1
    fi
fi

echo "[dax_cdp_ensure] Port CDP accessible. Execution de dax_cdp_send.py..."
python "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-send\dax_cdp_send.py" "$@"
