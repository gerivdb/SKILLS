#!/usr/bin/env python3
"""
wazaa_bus_relay_auto.py — Trouve l'onglet Gemini automatiquement et exécute le relais WAZAA.
"""

import sys
import json
import subprocess

# 1. Trouver l'onglet Gemini
result = subprocess.run(
    ["python", "-c", """
import json, urllib.request
resp = urllib.request.urlopen('http://127.0.0.1:9222/json/list', timeout=10)
tabs = json.load(resp)
for t in tabs:
    url = t.get('url', '')
    if 'gemini.google.com' in url and t.get('type') == 'page':
        print(t.get('id'))
        break
else:
    print('NOT_FOUND')
"""],
    capture_output=True, text=True, timeout=15
)
tab_id = result.stdout.strip()
if tab_id == "NOT_FOUND" or not tab_id:
    print(json.dumps({"ok": False, "error": "Aucun onglet Gemini trouvé"}, indent=2))
    sys.exit(1)

print(f"Onglet Gemini trouvé: {tab_id}", file=sys.stderr)

# 2. Exécuter le relais WAZAA avec ce tab_id
cmd = [
    "python", "D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\SKILLS\\wazaa-bus-relay\\impl\\wazaa_bus_relay.py",
    "--action", "TUNNEL_ENV2_ENV3_ESTABLISH",
    "--target", "WAZAA_BUS",
    "--skill", "wazaa-bus-relay",
    "--intent-hash", "0xSKILL_WAZAA_BUS_RELAY_20261125",
    "--state-before", "cdp_tunnel_direct",
    "--state-after", "wazaa_bus_relay_active",
    "--exit-code", "0",
    "--cdp-tab-id", tab_id
]
result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr, file=sys.stderr)
sys.exit(result.returncode)