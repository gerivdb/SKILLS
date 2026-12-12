#!/usr/bin/env python3
"""
dax_loop_repair_read_missing.py — Relit la réponse DOM manquante pour une rupture d'envoi sans lecture.
Usage : python dax_loop_repair_read_missing.py [proof_file] [dax_captures_dir]
Code de retour : 0 = réparé, 1 = échec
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


def main():
    proof_file = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    captures_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")

    if not proof_file:
        print("Usage: python dax_loop_repair_read_missing.py <proof_file> [captures_dir]")
        return 1

    if not proof_file.exists():
        print(f"ERREUR: fichier introuvable : {proof_file}")
        return 1

    tab = find_target_tab()
    if not tab:
        print("ERREUR: onglet cible introuvable")
        return 1

    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    cdp.send("Runtime.enable", {})
    cdp.send("DOM.enable", {})

    try:
        texts = cdp.send("Runtime.evaluate", {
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
        texts = texts.get("result", {}).get("result", {}).get("value", [])
        if not texts:
            print("ERREUR: aucun texte dans le DOM")
            return 1
        last = texts[-1]
        h = hash_sha256(last)
        ts_file = data_get_timestamp(proof_file).replace(":", "-")
        read_file = captures_dir / f"dax_{ts_file}_read.proof.json"
        proof = {
            "capture_type": "cdp_dom_read",
            "source_proof": proof_file.name,
            "response_text": last.strip(),
            "dom_hash_sha256": h,
            "timestamp_utc": now_utc(),
            "repaired": True,
            "repair_timestamp_utc": now_utc()
        }
        read_file.write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Réparé: preuve de lecture écrite -> {read_file.name}")
        print(f"  Réponse: {last.strip()[:200]}")
        print(f"  Hash SHA-256: {h}")
        print(f"  Horodatage UTC: {now_utc()}")
        return 0
    finally:
        cdp.close()


def data_get_timestamp(proof_file):
    try:
        data = json.loads(proof_file.read_text(encoding="utf-8"))
        return data.get("timestamp_utc", "unknown")
    except Exception:
        return "unknown"


if __name__ == "__main__":
    exit(main())
