#!/usr/bin/env python3
"""Diagnostic rapide de l'onglet Gemini actuel."""
import json, websocket, urllib.request

CDP_PORT = 9222

# Liste les onglets
resp = urllib.request.urlopen(f'http://127.0.0.1:{CDP_PORT}/json/list', timeout=10)
tabs = json.load(resp)
for t in tabs:
    url = t.get('url', '')
    if 'gemini.google.com' in url and t.get('type') == 'page':
        print(f"GEMINI TAB: id={t.get('id')} url={url[:120]} title={t.get('title','')[:80]}")
    elif t.get('type') == 'page':
        print(f"OTHER TAB: id={t.get('id')} url={url[:120]} title={t.get('title','')[:80]}")

# Pour chaque onglet page, lis le titre et un peu de contenu
resp2 = urllib.request.urlopen(f'http://127.0.0.1:{CDP_PORT}/json', timeout=10)
tabs2 = json.load(resp2)
for t in tabs2:
    if t.get('type') != 'page':
        continue
    tab_id = t.get('id')
    ws_url = t.get('webSocketDebuggerUrl')
    url = t.get('url', '')
    print(f"\n--- Tab {tab_id} ---")
    print(f"URL: {url[:120]}")
    try:
        ws = websocket.create_connection(ws_url, timeout=10)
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
        # Titre
        r = send('Runtime.evaluate', {'expression': 'document.title', 'returnByValue': True})
        title = r.get('result', {}).get('result', {}).get('value', '')
        print(f"Title: {title}")
        # Longueur du body text
        r = send('Runtime.evaluate', {'expression': 'document.body.innerText.length', 'returnByValue': True})
        body_len = r.get('result', {}).get('result', {}).get('value', 0)
        print(f"Body text length: {body_len}")
        # Chercher des éléments de réponse
        r = send('Runtime.evaluate', {'expression': 'document.querySelectorAll("div.markdown-main-panel.md-content").length', 'returnByValue': True})
        resp_count = r.get('result', {}).get('result', {}).get('value', 0)
        print(f"Response elements: {resp_count}")
        # Chercher des éléments de saisie
        r = send('Runtime.evaluate', {'expression': 'document.querySelector("div.ql-editor.textarea") ? "found" : "not_found"', 'returnByValue': True})
        input_found = r.get('result', {}).get('result', {}).get('value', '')
        print(f"Input selector: {input_found}")
        # Chercher le bouton envoyer
        r = send('Runtime.evaluate', {'expression': 'document.querySelector("button[aria-label=\"Envoyer un message\"]") ? "found" : "not_found"', 'returnByValue': True})
        btn_found = r.get('result', {}).get('result', {}).get('value', '')
        print(f"Send button: {btn_found}")
        ws.close()
    except Exception as e:
        print(f"Error: {e}")