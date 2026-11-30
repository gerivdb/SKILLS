#!/usr/bin/env python3
"""Lecture complète du DOM de l'onglet Gemini - tout le contenu textuel."""
import json, websocket, urllib.request, time, hashlib
from datetime import datetime, timezone

CDP_PORT = 9222
TAB_ID = "72CA41F189B8D4DA3862630A04B3CB7B"

def now_utc(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

resp = urllib.request.urlopen(f'http://127.0.0.1:{CDP_PORT}/json', timeout=10)
tabs = json.load(resp)
ws_url = None
for t in tabs:
    if t.get('id') == TAB_ID:
        ws_url = t.get('webSocketDebuggerUrl')
        break

ws = websocket.create_connection(ws_url, timeout=30)
cid = [0]
def send(method, params):
    cid[0] += 1
    msg = {'id': cid[0], 'method': method, 'params': params or {}}
    ws.send(json.dumps(msg))
    while True:
        raw = ws.recv()
        r = json.loads(raw)
        if r.get('id') == cid[0]:
            return r

send('Page.enable', {})
send('Runtime.enable', {})

# Lire tout le texte du body
expr = "document.body.innerText"
r = send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
value = r.get('result', {}).get('result', {}).get('value', '')
print(f"=== TEXTE COMPLET DU BODY ({len(value)} caractères) ===")
print(value)
print("=== FIN ===")

ws.close()