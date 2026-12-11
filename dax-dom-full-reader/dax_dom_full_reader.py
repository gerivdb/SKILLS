#!/usr/bin/env python3
"""
dax_dom_full_reader.py — Extraction du texte intégral du dernier bloc réponse dans le DOM.
Usage : python dax_dom_full_reader.py [fragment_url]
Code de retour : 0 = succès, 1 = aucun texte trouvé
"""

import json
import sys
import urllib.request
import websocket
import hashlib
from datetime import datetime, timezone

CDP = "http://127.0.0.1:9222"
TARGET_URL_FRAGMENT = "dc74e7b18d0c7f05"


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def find_target_tab(fragment=TARGET_URL_FRAGMENT):
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    for t in tabs:
        if fragment in t.get("url", ""):
            return t
    return None


class CDPSession:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
        self.cid = [0]

    def send(self, method, params={}):
        self.cid[0] += 1
        cid = self.cid[0]
        self.ws.send(json.dumps({"id": cid, "method": method, "params": params}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == cid:
                return r

    def close(self):
        self.ws.close()


def get_texts(cdp):
    r = cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const texts = [];
            let node;
            while (node = walker.nextNode()) {
                const t = node.textContent.trim();
                if (t.length > 10) texts.push(t);
            }
            return texts;
        })()
        ''',
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", [])


def main():
    fragment = sys.argv[1] if len(sys.argv) > 1 else TARGET_URL_FRAGMENT
    tab = find_target_tab(fragment)
    if not tab:
        print("ERREUR: onglet cible introuvable")
        return 1
    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    cdp.send("Runtime.enable", {})
    cdp.send("DOM.enable", {})
    try:
        texts = get_texts(cdp)
        if not texts:
            print("ERREUR: aucun texte dans le DOM")
            return 1
        # Dernier bloc significatif (réponse de l'interlocuteur)
        last = texts[-1]
        h = hashlib.sha256(last.encode("utf-8")).hexdigest()
        print(f"Dernier bloc ({len(last)} chars): {last[:300]}")
        print(f"Hash SHA-256: {h}")
        print(f"Horodatage UTC: {now_utc()}")
        return 0
    finally:
        cdp.close()


if __name__ == "__main__":
    exit(main())
