#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DAX Tests Répétés — Validation de répétabilité des captures CDP sur Gemini.
Exécute N captures successives sur le même onglet et compare les hashs DOM
pour détecter les boucles stériles ou les variations inattendues.
Sans dépendance externe.
"""

import json
import urllib.request
import websocket
import time
import hashlib
import sys
import os
from datetime import datetime, timezone

CDP = "http://127.0.0.1:9222"
OUTDIR = "D:\\DO\\WEB\\TOOLS\\L1-INFRA\\GATEWAY-MANAGER\\dax_captures"


def list_tabs():
    tabs = json.loads(urllib.request.urlopen(CDP + "/json", timeout=5).read())
    return [t for t in tabs if t.get("type") == "page"]


def find_tab(tabs, fragment=None):
    if fragment:
        for t in tabs:
            if fragment.lower() in t.get("url", "").lower():
                return t
    for t in tabs:
        if t.get("url", "").startswith("http"):
            return t
    return None


def cdp_eval(ws_url, expression):
    ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
    cid = [0]

    def send(method, params={}):
        cid[0] += 1
        ws.send(json.dumps({"id": cid[0], "method": method, "params": params}))
        while True:
            r = json.loads(ws.recv())
            if r.get("id") == cid[0]:
                return r

    send("Runtime.enable", {})
    send("DOM.enable", {})
    r = send("Runtime.evaluate", {
        "expression": expression,
        "returnByValue": True,
        "awaitPromise": True
    })
    ws.close()
    return r


def capture_dom(tab):
    ws_url = tab["webSocketDebuggerUrl"]
    r = cdp_eval(ws_url, "document.body.outerHTML")
    body_val = r.get("result", {}).get("result", {}).get("value", "")
    dom_hash = hashlib.sha256(body_val.encode("utf-8")).hexdigest() if body_val else "EMPTY"
    return {
        "tab_id": tab.get("id"),
        "url": tab.get("url"),
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "dom_hash_sha256": dom_hash,
        "dom_length": len(body_val)
    }


def main():
    nb_essais = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    fragment = sys.argv[2] if len(sys.argv) > 2 else "gemini.google.com"

    tabs = list_tabs()
    if not tabs:
        print("ERREUR: Aucun onglet de type 'page' trouvé sur le CDP.")
        return 1

    tab = find_tab(tabs, fragment)
    if not tab:
        print("ERREUR: Aucun onglet cible trouvé.")
        for t in tabs:
            print(f"  - {t.get('id')} | {t.get('title','')} | {t.get('url','')}")
        return 1

    print(f"Cible: {tab.get('id')} | {tab.get('title','')} | {tab.get('url','')}")
    print(f"Nombre d'essais: {nb_essais}")
    print()

    resultats = []
    for i in range(nb_essais):
        try:
            cap = capture_dom(tab)
            resultats.append(cap)
            print(f"Essai {i+1}/{nb_essais}: hash={cap['dom_hash_sha256'][:16]}... | longueur={cap['dom_length']} | ts={cap['timestamp_utc']}")
        except Exception as e:
            print(f"Essai {i+1}/{nb_essais}: ERREUR: {e}")
            resultats.append({"essai": i+1, "erreur": str(e)})
        time.sleep(2)

    # Analyse de répétabilité
    hashs = [r["dom_hash_sha256"] for r in resultats if "dom_hash_sha256" in r]
    uniques = set(hashs)

    print()
    print("=== RÉSULTATS DE RÉPÉTABILITÉ ===")
    print(f"Essais réussis: {len(hashs)}/{nb_essais}")
    print(f"Hashs uniques: {len(uniques)}")
    if len(uniques) == 1:
        print("CONCLUSION: DOM stable entre les essais (pas de boucle stérile détectée sur cette période).")
    elif len(uniques) > 1:
        print("CONCLUSION: Le DOM varie entre les essais (streaming en cours ou contenu dynamique).")
    else:
        print("CONCLUSION: Aucun hash valide collecté.")

    # Écriture du rapport de test
    os.makedirs(OUTDIR, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    rapport = {
        "wal": "0x243",
        "test_type": "dax_repeatability",
        "target_tab": tab.get("id"),
        "target_url": tab.get("url"),
        "nb_essais": nb_essais,
        "essais_reussis": len(hashs),
        "hashs_uniques": len(uniques),
        "dom_stable": len(uniques) == 1,
        "resultats": resultats,
        "timestamp_utc": ts
    }

    chemin = f"{OUTDIR}/dax_repeatability_{ts}.json"
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=2)
    print(f"\nRapport écrit: {chemin}")

    return 0 if len(hashs) > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
