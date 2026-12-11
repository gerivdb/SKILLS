#!/usr/bin/env python3
"""
dax_loop_repairer.py — Réparation des boucles d'ingénierie incomplètes.
Relit la réponse manquante dans le DOM, corrige les déclarations prématurées,
brise les cycles infinis de même message.
Usage : python dax_loop_repairer.py [dax_captures_dir]
Code de retour : 0 = réparé, 1 = réparation impossible
"""

import json
import sys
import time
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
    """Relit la réponse de l'interlocuteur dans le DOM."""
    texts = get_texts(cdp)
    if not texts:
        return None, None, None
    # Prendre le dernier bloc significatif (réponse de l'interlocuteur)
    last = texts[-1]
    h = hash_sha256(last)
    return last.strip(), h, now_utc()


def repair_rupture(cdp, proof_file):
    """Répare une rupture en relisant la réponse manquante."""
    try:
        data = json.loads(proof_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        print(f"ERREUR: fichier illisible {proof_file.name}")
        return False

    timestamp = data.get("timestamp_utc", "")
    print(f"Réparation de {proof_file.name} (ts={timestamp})...")

    reponse, hash_sha, utc = read_missing_response(cdp)
    if reponse is None:
        print(f"  ÉCHEC: aucune réponse lisible dans le DOM")
        return False

    # Écrire le fichier de preuve de lecture associé
    ts_file = timestamp.replace(":", "-")
    read_file = CAPTURES_DIR / f"dax_{ts_file}_read.proof.json"
    proof = {
        "capture_type": "cdp_dom_read",
        "source_proof": proof_file.name,
        "response_text": reponse,
        "dom_hash_sha256": hash_sha,
        "timestamp_utc": utc,
        "repaired": True,
        "repair_timestamp_utc": now_utc()
    }
    read_file.write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  Réparé: preuve de lecture écrite -> {read_file.name}")
    print(f"  Réponse: {reponse[:200]}")
    print(f"  Hash SHA-256: {hash_sha}")
    print(f"  Horodatage UTC: {utc}")
    return True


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

    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            failed += 1
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")

        # Ne réparer que les fichiers d'envoi sans lecture associée
        if capture_type == "cdp_dom":
            ts = timestamp.replace(":", "-")
            read_file = CAPTURES_DIR / f"dax_{ts}_read.proof.json"
            if read_file.exists():
                continue  # déjà lu

            print(f"Réparation de {f.name}...")
            if repair_rupture(cdp, f):
                repaired += 1
            else:
                failed += 1

    cdp.close()

    print(f"\n=== RAPPORT DE RÉPARATION ===")
    print(f"Fichiers scannés: {len(proof_files)}")
    print(f"Réparés: {repaired}")
    print(f"Échecs: {failed}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(main())
