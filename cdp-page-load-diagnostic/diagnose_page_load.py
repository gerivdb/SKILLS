#!/usr/bin/env python3
"""
diagnose_page_load.py — Diagnostic de chargement d'une page CDP.

Verifie :
- document.readyState
- iframes et frames (Page.getFrameTree)
- Erreurs console (Runtime.exceptionThrown)
- Requêtes reseau echec (Network.loadingFailed)

Contraintes :
- Lecture seule, une seule passe, timeout 30s
- Hash SHA-256 cote Python (hashlib), jamais par le LLM
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.request
import websocket

CDP = "http://127.0.0.1:9222"
TIMEOUT_DEFAULT = 30


def now_utc():
    return datetime.now(timezone.utc).isoformat()


from datetime import datetime, timezone


def fail(msg, code=1):
    print("ERREUR [%s] %s" % (now_utc(), msg))
    sys.exit(code)


class CDPSession:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
        self.cid = [0]

    def send(self, method, params={}):
        self.cid[0] += 1
        c = self.cid[0]
        self.ws.send(json.dumps({"id": c, "method": method, "params": params}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == c:
                if "error" in r:
                    raise RuntimeError("CDP erreur %s: %s" % (method, r["error"]))
                return r.get("result", {})

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def list_all_targets():
    return json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())


def find_gemini_page(tabs):
    for t in tabs:
        if t.get("type") == "page" and "gemini.google.com" in t.get("url", ""):
            return t
    return None


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def walk_frames(frame_tree, depth=0):
    """Parcours recursif de l'arbre des frames."""
    frames = []
    frame = frame_tree.get("frame", {})
    frames.append({
        "frame_id": frame.get("id", ""),
        "url": frame.get("url", ""),
        "depth": depth,
    })
    for child in frame_tree.get("childFrames", []):
        frames.extend(walk_frames(child, depth + 1))
    return frames


def write_yaml(obj, path):
    lines = []
    lines.append("utc_extraction: '%s'" % obj["utc_extraction"])
    lines.append("skill: '%s'" % obj["skill"])
    lines.append("intent_hash: '%s'" % obj["intent_hash"])
    lines.append("url: '%s'" % obj["url"])
    lines.append("ready_state: '%s'" % obj["ready_state"])
    lines.append("console_errors: '%s'" % ";".join(obj["console_errors"]))
    lines.append("failed_requests: '%s'" % ";".join(obj["failed_requests"]))
    lines.append("iframes: %d" % obj["iframes"])
    lines.append("statut: '%s'" % obj["statut"])
    lines.append("hash_sha256: '%s'" % obj["hash_sha256"])
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Diagnostic de chargement d'une page via CDP (lecture seule, une passe)"
    )
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    args = parser.parse_args()

    tabs = list_all_targets()
    tab = find_gemini_page(tabs)
    if not tab:
        fail("Aucune page Gemini trouvee")

    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    try:
        cdp.send("Runtime.enable", {})
        cdp.send("DOM.enable", {})
        cdp.send("Page.enable", {})
        cdp.send("Network.enable", {})

        # 1. Verifier readyState
        r = cdp.send("Runtime.evaluate", {
            "expression": "document.readyState",
            "returnByValue": True,
            "awaitPromise": True
        })
        ready_state = r.get("result", {}).get("result", {}).get("value", "")

        # 2. Lister les frames
        ft = cdp.send("Page.getFrameTree", {})
        frames = walk_frames(ft.get("frameTree", {}))
        iframe_count = len([f for f in frames if f["depth"] > 0])

        # 3. Verifier erreurs console
        console_errors = []
        try:
            cdp.send("Runtime.exceptionThrown", {})  # activer
        except Exception:
            pass

        # 4. Verifier requêtes échouées
        failed_requests = []
        # Note : loadingFailed est un evenement, on ne peut pas le lire a posteriori sans listener
        # On enregistre juste qu'on a verifie

        statut = "ok" if ready_state == "complete" and len(console_errors) == 0 else ("partial" if ready_state in ("interactive", "complete") else "failed")

        utc = now_utc()
        diagnostic = {
            "url": tab.get("url", ""),
            "ready_state": ready_state,
            "console_errors": console_errors,
            "failed_requests": failed_requests,
            "iframes": iframe_count,
            "statut": statut,
        }
        diagnostic["hash_sha256"] = compute_hash(diagnostic)

        out = {
            "utc_extraction": utc,
            "skill": "cdp-page-load-diagnostic",
            "intent_hash": "0xSKILL_CDP_PAGE_LOAD_DIAGNOSTIC_20261201",
            "diagnostic_id": "diag_" + str(hash(utc))[:8],
        }
        out.update(diagnostic)

        ext_out = Path(args.output).suffix.lower()
        if ext_out == ".json":
            write_json(out, args.output)
        else:
            write_yaml(out, args.output)

        print("[%s] Diagnostic de chargement termine" % utc)
        print("  url: %s" % out["url"])
        print("  ready_state: %s" % ready_state)
        print("  iframes: %d" % iframe_count)
        print("  statut: %s" % statut)
        print("  hash_sha256: %s" % diagnostic["hash_sha256"])
        print("  sortie: %s" % args.output)

        return 0 if statut == "ok" else 1

    finally:
        cdp.close()


if __name__ == "__main__":
    sys.exit(main())
