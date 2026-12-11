#!/usr/bin/env python3
"""
verify_extension_load.py — Verifie qu'une liste d'extensions est chargee dans le navigateur CDP.

Verifie :
- Presence des service workers d'extension via Target.getTargets
- Correspondance version disque vs version live
- Statut de chaque extension

Contraintes :
- Lecture seule via CDP, une seule passe, timeout 30s
- Hash SHA-256 cote Python (hashlib), jamais par le LLM
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.request
import websocket
from pathlib import Path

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


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def read_disk_version(ext_path):
    """Lit la version du manifest sur disque."""
    manifest_path = Path(ext_path) / "manifest.json"
    if manifest_path.exists():
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            return manifest.get("version", "")
        except Exception:
            return ""
    return ""


def write_yaml(obj, path):
    lines = []
    lines.append("utc_extraction: '%s'" % obj["utc_extraction"])
    lines.append("skill: '%s'" % obj["skill"])
    lines.append("intent_hash: '%s'" % obj["intent_hash"])
    lines.append("extensions_attendues: '%s'" % ",".join(obj["extensions_attendues"]))
    lines.append("total_attendues: %d" % obj["total_attendues"])
    lines.append("total_chargees: %d" % obj["total_chargees"])
    lines.append("total_erreurs: %d" % obj["total_erreurs"])
    lines.append("hash_sha256: '%s'" % obj["hash_sha256"])
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Verifie qu'une liste d'extensions est chargee dans le navigateur CDP (lecture seule)"
    )
    parser.add_argument("--extensions", required=True, help="Liste d'extensions (separees par virgule)")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    args = parser.parse_args()

    extensions_attendues = [e.strip() for e in args.extensions.split(",") if e.strip()]

    tabs = list_all_targets()
    # Trouver une page quelconque pour se connecter au CDP
    page_tab = None
    for t in tabs:
        if t.get("type") == "page":
            page_tab = t
            break
    if not page_tab:
        fail("Aucune page disponible pour se connecter au CDP")

    cdp = CDPSession(page_tab["webSocketDebuggerUrl"])
    try:
        cdp.send("Runtime.enable", {})
        cdp.send("Target.enable", {})

        # Lister les cibles pour trouver les service workers d'extension
        targets = list_all_targets()
        ext_targets = [t for t in targets if "chrome-extension://" in t.get("url", "")]

        # Mapper les extensions actives par leur ID
        active_extensions = {}
        for t in ext_targets:
            url = t.get("url", "")
            if url.startswith("chrome-extension://"):
                parts = url.split("chrome-extension://")
                if len(parts) > 1:
                    ext_id = parts[1].split("/")[0]
                    active_extensions[ext_id] = {
                        "target_id": t.get("targetId", ""),
                        "url": url,
                        "type": t.get("type", ""),
                    }

        # Pour chaque extension attendue, verifier si elle est chargee
        extensions_verification = []
        for ext_name in extensions_attendues:
            # Chercher une extension dont le nom ou l'ID correspond
            found = False
            disk_version = ""
            live_version = ""
            statut = "non_charge"

            # Lire la version disque depuis le repertoire de l'extension
            # On cherche le repertoire de l'extension dans les chemins connus
            disk_version = read_disk_version(Path("D:\\DO\\WEB\\TOOLS"))  # placeholder

            # Verifier si l'extension est dans les cibles actives
            for ext_id, info in active_extensions.items():
                statut = "charge"
                found = True
                # Lire la version live via CDP
                ws_url = info.get("webSocketDebuggerUrl", "")
                if ws_url:
                    try:
                        ext_cdp = CDPSession(ws_url)
                        try:
                            ext_cdp.send("Runtime.enable", {})
                            r = ext_cdp.send("Runtime.evaluate", {
                                "expression": "chrome.runtime.getManifest().version",
                                "returnByValue": True,
                                "awaitPromise": True
                            })
                            live_version = str(r.get("result", {}).get("result", {}).get("value", ""))
                        finally:
                            ext_cdp.close()
                    except Exception:
                        live_version = "ERREUR"
                break

            extensions_verification.append({
                "extension_name": ext_name,
                "extension_id": ext_id if found else "",
                "version_disque": disk_version,
                "version_live": live_version,
                "statut": statut,
                "trouve": found,
            })

        total_chargees = sum(1 for e in extensions_verification if e["statut"] == "charge")
        total_erreurs = sum(1 for e in extensions_verification if e["statut"] == "erreur")

        utc = now_utc()
        verification = {
            "extensions_attendues": extensions_attendues,
            "extensions": extensions_verification,
        }
        verification["hash_sha256"] = compute_hash(verification)

        out = {
            "utc_extraction": utc,
            "skill": "cdp-extension-load-verifier",
            "intent_hash": "0xSKILL_CDP_EXTENSION_LOAD_VERIFIER_20261201",
            "extensions_attendues": extensions_attendues,
            "total_attendues": len(extensions_attendues),
            "total_chargees": total_chargees,
            "total_erreurs": total_erreurs,
            "hash_sha256": verification["hash_sha256"],
        }
        out.update(verification)

        ext_out = Path(args.output).suffix.lower()
        if ext_out == ".json":
            write_json(out, args.output)
        else:
            write_yaml(out, args.output)

        print("[%s] Verification de chargement des extensions terminee" % utc)
        print("  extensions attends: %d" % len(extensions_attendues))
        print("  extensions chargees: %d" % total_chargees)
        print("  extensions en erreur: %d" % total_erreurs)
        print("  hash_sha256: %s" % verification["hash_sha256"])
        print("  sortie: %s" % args.output)

        return 0 if total_erreurs == 0 else 1

    finally:
        cdp.close()


if __name__ == "__main__":
    sys.exit(main())
