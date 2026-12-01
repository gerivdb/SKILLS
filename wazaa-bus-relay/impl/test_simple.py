#!/usr/bin/env python3
"""Test rapide : injecter un message simple dans l'onglet Gemini principal et lire la réponse."""
import json, websocket, urllib.request, time, hashlib

CDP_PORT = 9222
TAB_ID = "72CA41F189B8D4DA3862630A04B3CB7B"

def sha256(text): return hashlib.sha256(text.encode()).hexdigest()
def now_utc(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

from datetime import datetime, timezone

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

# Injecter un message simple de test
prompt = "Test relais WAZAA - reponds simplement 'OK WAZAA RECU' si tu lis ce message."
inject_expr = (
    f"var input = document.querySelector('div.ql-editor.textarea');"
    f"if(input) {{ input.focus(); input.textContent = {json.dumps(prompt)};"
    f"input.innerText = {json.dumps(prompt)};"
    f"var ev = new Event('input', {{bubbles: true}}); input.dispatchEvent(ev);"
    f"'ok:' + input.textContent.length + ' chars'; }} else 'not_found'"
)
r = send('Runtime.evaluate', {'expression': inject_expr, 'returnByValue': True})
print(f"Inject: {r.get('result', {}).get('result', {}).get('value', '')}")

# Cliquer sur Envoyer - essayer plusieurs sélecteurs
for sel in ['button[aria-label="Envoyer un message"]', 'button[aria-label*="Envoyer"]', 'button[data-testid*="send"]', 'button:has-text("Envoyer")']:
    send_expr = f"var btn = document.querySelector('{sel}'); if(btn) {{ btn.focus(); btn.click(); 'clicked:' + '{sel}'; }} else 'not_found'"
    r = send('Runtime.evaluate', {'expression': send_expr, 'returnByValue': True})
    val = r.get('result', {}).get('result', {}).get('value', '')
    print(f"Send {sel}: {val}")
    if 'clicked' in str(val):
        break

# Attendre et lire la réponse
time.sleep(5)
read_expr = (
    f"var els = document.querySelectorAll('div.markdown-main-panel.md-content');"
    f"if(els.length === 0) {{ 'no_elements'; }}"
    f"{{ var last = els[els.length - 1]; last.innerText.trim(); }}"
)
for i in range(10):
    r = send('Runtime.evaluate', {'expression': read_expr, 'returnByValue': True})
    val = r.get('result', {}).get('result', {}).get('value', '')
    if val and 'no_elements' not in str(val) and len(str(val)) > 10:
        print(f"Response ({i}): {str(val)[:500]}")
        break
    time.sleep(2)
else:
    print("No response received")

ws.close()