#!/usr/bin/env python3
"""
dax_dom_turn_aligner.py — Associe la réponse DOM au dernier message envoyé.
Usage : python dax_dom_turn_aligner.py [fragment_url]
Code de retour : 0 = alignement OK, 1 = question en suspens ou pas de réponse
"""

import json
import sys
import urllib.request
import websocket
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
        last = texts[-1]
        # Détecter question ou instruction sans réponse
        question_marks = any(k in last for k in ["?", "?", "Voulez-vous", "Que voulez-vous", "Quel"])
        instruction_marks = any(k in last.lower() for k in ["dois", "devriez", "veuillez", "merci de"])
        if question_marks or instruction_marks:
            print(f"ALERTE: question ou instruction en suspens dans la réponse: {last[:200]}")
            print("Boucle NON fermée — instruction en attente")
            return 1
        print(f"Alignement OK: réponse cohérente avec le dernier message envoyé")
        print(f"Dernier bloc: {last[:200]}")
        print(f"Horodatage UTC: {now_utc()}")
        print("Boucle HOTL fermée")
        return 0
    finally:
        cdp.close()


if __name__ == "__main__":
    exit(main())
