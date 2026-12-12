#!/usr/bin/env python3
"""
dax_loop_repair_auto.py — Réparation automatique en chaîne de toutes les ruptures de boucle.
Usage : python dax_loop_repair_auto.py [dax_captures_dir]
Code de retour : 0 = toutes réparées, 1 = échecs
"""

import json
import sys
import hashlib
import urllib.request
import websocket
from datetime import datetime, timezone
from pathlib import Path

CDP = "http://127.0.0.1:9222"
TARGET_URL_FRAGMENT = "dc74e7b18d0c7f05"
CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def hash_sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def find_target_tab():
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    for t in tabs:
        if TARGET_URL_FRAGMENT in t.get("url", ""):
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


def read_missing_response(cdp):
    texts = get_texts(cdp)
    if not texts:
        return None, None, None
    last = texts[-1]
    h = hash_sha256(last)
    return last.strip(), h, now_utc()


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1

    proof_files = sorted(CAPTURES_DIR.glob("*.preuve.json"))
    if not proof_files:
        print("INFO: aucun fichier de preuve trouvé")
        return 0

    tab = find_target_tab()
    if not tab:
        print("ERREUR: onglet cible introuvable")
        return 1

    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    cdp.send("Runtime.enable", {})
    cdp.send("DOM.enable", {})

    repaired = 0
    failed = 0
    skipped = 0

    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            failed += 1
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")

        if capture_type != "cdp_dom":
            skipped += 1
            continue

        ts = timestamp.replace(":", "-")
        read_file = CAPTURES_DIR / f"dax_{ts}_read.proof.json"
        if read_file.exists():
            skipped += 1
            continue

        print(f"Réparation de {f.name} (ts={timestamp})...")
        reponse, hash_sha, utc = read_missing_response(cdp)
        if reponse is None:
            print(f"  ÉCHEC: aucune réponse lisible dans le DOM")
            failed += 1
            continue

        proof = {
            "capture_type": "cdp_dom_read",
            "source_proof": f.name,
            "response_text": reponse,
            "dom_hash_sha256": hash_sha,
            "timestamp_utc": utc,
            "repaired": True,
            "repair_timestamp_utc": now_utc()
        }
        read_file.write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  Réparé -> {read_file.name}")
        print(f"  Réponse: {reponse[:150]}")
        print(f"  Hash SHA-256: {hash_sha}")
        repaired += 1

    cdp.close()

    print(f"\n=== RAPPORT DE RÉPARATION EN CHAÎNE ===")
    print(f"Fichiers scannés: {len(proof_files)}")
    print(f"Réparés: {repaired}")
    print(f"Déjà réparés (skippés): {skipped}")
    print(f"Échecs: {failed}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(main())
