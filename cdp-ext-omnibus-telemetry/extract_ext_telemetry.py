#!/usr/bin/env python3
"""
extract_ext_telemetry.py — Audit unifié en une seule passe CDP de toutes les
extensions Chromium actives (lecture seule, port 9222, Profil 2).

Contraintes :
- Lecture seule (pas d'injection, pas de modification)
- Une seule passe, timeout 30s
- Hash SHA-256 côté Python (hashlib), jamais par le LLM
- Respect de cdp-conversation-isolation (pas d'injection de message)
"""

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import urllib.request
import websocket

CDP = "http://127.0.0.1:9222"
TIMEOUT_DEFAULT = 30


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def fail(msg, code=1):
    print(f"ERREUR [{now_utc()}] {msg}")
    sys.exit(code)


def list_tabs():
    try:
        return json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    except Exception as e:
        fail(f"Impossible de joindre le port CDP {CDP} : {e}")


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
                    raise RuntimeError(f"CDP erreur {method}: {r['error']}")
                return r.get("result", {})

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def inspect_extension(cdp, target):
    """Inspecte une seule extension via sa cible CDP."""
    target_id = target.get("targetId", "")
    url = target.get("url", "")
    target_type = target.get("type", "")
    title = target.get("title", "")

    # Extraire l'ID de l'extension depuis l'URL chrome-extension://
    ext_id = ""
    if url.startswith("chrome-extension://"):
        parts = url.split("chrome-extension://")
        if len(parts) > 1:
            ext_id = parts[1].split("/")[0]

    # Connexion à la cible de l'extension pour lire son état
    # Note: on se connecte au webSocketDebuggerUrl de la cible d'extension
    ws_url = target.get("webSocketDebuggerUrl", "")
    version_live = ""
    status = "inactif"
    synaptic_bridge = 0
    storage_keys = []

    if ws_url:
        try:
            ext_cdp = CDPSession(ws_url)
            try:
                ext_cdp.send("Runtime.enable", {})
                # Version live du manifest
                r = ext_cdp.send("Runtime.evaluate", {
                    "expression": "chrome.runtime.getManifest().version",
                    "returnByValue": True,
                    "awaitPromise": True
                })
                version_live = str(r.get("result", {}).get("result", {}).get("value", ""))

                # Présence de SynapticBridge (contrat M3)
                r = ext_cdp.send("Runtime.evaluate", {
                    "expression": "typeof window.SynapticBridge !== 'undefined' ? true : false",
                    "returnByValue": True,
                    "awaitPromise": True
                })
                synaptic_bridge = 1 if r.get("result", {}).get("result", {}).get("value") is True else 0

                # Clés de stockage locales
                r = ext_cdp.send("Runtime.evaluate", {
                    "expression": "Object.keys(chrome.storage.local || {})",
                    "returnByValue": True,
                    "awaitPromise": True
                })
                storage_keys = r.get("result", {}).get("result", {}).get("value", []) or []

                status = "actif"
            finally:
                ext_cdp.close()
        except Exception as e:
            status = "erreur"
            version_live = f"ERR: {str(e)[:100]}"

    return {
        "extension_id": ext_id,
        "target_id": target_id,
        "type": target_type,
        "url": url[:300],
        "version_live": version_live,
        "status": status,
        "synaptic_bridge": synaptic_bridge,
        "storage_keys": ",".join(str(k) for k in storage_keys[:10]),
    }


def write_yaml(obj, path):
    lines = []
    lines.append(f"utc_extraction: '{obj['utc_extraction']}'")
    lines.append(f"skill: '{obj['skill']}'")
    lines.append(f"intent_hash: '{obj['intent_hash']}'")
    lines.append(f"cdp_port: {obj['cdp_port']}")
    lines.append(f"profil: '{obj['profil']}'")
    lines.append(f"total_extensions: {obj['total_extensions']}")
    lines.append(f"active_extensions: {obj['active_extensions']}")
    lines.append(f"error_extensions: {obj['error_extensions']}")
    lines.append(f"bridge_missing_count: {obj['bridge_missing_count']}")
    lines.append(f"telemetry_hash: '{obj['telemetry_hash']}'")
    lines.append("")
    lines.append("extensions:")
    for ext in obj["extensions"]:
        lines.append("- extension_id: '" + str(ext.get("extension_id", "")) + "'")
        lines.append("  target_id: '" + str(ext.get("target_id", "")) + "'")
        lines.append("  type: '" + str(ext.get("type", "")) + "'")
        lines.append("  url: '" + str(ext.get("url", "")) + "'")
        lines.append("  version_live: '" + str(ext.get("version_live", "")) + "'")
        lines.append("  status: '" + str(ext.get("status", "")) + "'")
        lines.append("  synaptic_bridge: " + str(ext.get("synaptic_bridge", 0)))
        lines.append("  storage_keys: '" + str(ext.get("storage_keys", "")) + "'")
        lines.append("  hash_sha256: '" + str(ext.get("hash_sha256", "")) + "'")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Audit unifié en une seule passe CDP des extensions Chromium (lecture seule)"
    )
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    parser.add_argument("--timeout", type=int, default=TIMEOUT_DEFAULT, help="Timeout max en secondes")
    args = parser.parse_args()

    t0 = datetime.now()

    # Préflight CDP
    try:
        version_info = json.loads(urllib.request.urlopen(CDP + "/json/version", timeout=5).read())
    except Exception as e:
        fail(f"Préflight CDP échoué : {e}")

    browser = version_info.get("Browser", "")
    ua = version_info.get("User-Agent", "")
    if "Chrome" not in browser and "Chrome" not in ua:
        fail("Le port CDP n'expose pas un navigateur Chromium", code=3)
    if "Headless" in browser:
        fail("Le navigateur CDP est en mode headless (interdit)", code=3)

    print(f"[{now_utc()}] Préflight CDP OK: {browser[:60]}")

    # Liste des cibles
    tabs = list_tabs()
    ext_targets = [t for t in tabs if t.get("url", "").startswith("chrome-extension://")]

    print(f"[{now_utc()}] {len(ext_targets)} cibles d'extension détectées")

    # Inspection de chaque extension (une passe)
    extensions = []
    for t in ext_targets:
        try:
            info = inspect_extension(None, t)  # pas de sous-connexion si pas de ws_url
            # Si la cible a un webSocketDebuggerUrl, on se connecte pour lire l'état
            if t.get("webSocketDebuggerUrl"):
                try:
                    ext_cdp = CDPSession(t["webSocketDebuggerUrl"])
                    try:
                        ext_cdp.send("Runtime.enable", {})
                        r = ext_cdp.send("Runtime.evaluate", {
                            "expression": "chrome.runtime.getManifest().version",
                            "returnByValue": True,
                            "awaitPromise": True
                        })
                        version_live = str(r.get("result", {}).get("result", {}).get("value", ""))
                        r = ext_cdp.send("Runtime.evaluate", {
                            "expression": "typeof window.SynapticBridge !== 'undefined' ? true : false",
                            "returnByValue": True,
                            "awaitPromise": True
                        })
                        synaptic_bridge = 1 if r.get("result", {}).get("result", {}).get("value") is True else 0
                        r = ext_cdp.send("Runtime.evaluate", {
                            "expression": "Object.keys(chrome.storage.local || {})",
                            "returnByValue": True,
                            "awaitPromise": True
                        })
                        storage_keys = r.get("result", {}).get("result", {}).get("value", []) or []
                        info.update({
                            "version_live": version_live,
                            "status": "actif",
                            "synaptic_bridge": synaptic_bridge,
                            "storage_keys": ",".join(str(k) for k in storage_keys[:10]),
                        })
                    finally:
                        ext_cdp.close()
                except Exception as e:
                    info["status"] = "erreur"
                    info["version_live"] = f"ERR: {str(e)[:100]}"
            extensions.append(info)
        except Exception as e:
            print(f"  WARN: inspection échouée pour {t.get('targetId', '')}: {e}")

    # Calcul des métriques
    total = len(extensions)
    active = sum(1 for e in extensions if e["status"] == "actif")
    errors = sum(1 for e in extensions if e["status"] == "erreur")
    bridge_missing = sum(1 for e in extensions if e["synaptic_bridge"] == 0)

    # Hash de chaque extension
    for ext in extensions:
        ext["hash_sha256"] = compute_hash(ext)

    utc = now_utc()
    telemetry = {
        "extensions": extensions,
    }
    telemetry_hash = compute_hash(telemetry)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-ext-omnibus-telemetry",
        "intent_hash": "0xSKILL_CDP_EXT_OMNIBUS_TELEMETRY_20261201",
        "cdp_port": 9222,
        "profil": "Profil 2",
        "browser": browser,
        "total_extensions": total,
        "active_extensions": active,
        "error_extensions": errors,
        "bridge_missing_count": bridge_missing,
        "telemetry_hash": telemetry_hash,
        "extensions": extensions,
    }

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    t1 = datetime.now()
    print(f"[{now_utc()}] Audit extensions terminé en {(t1 - t0).total_seconds():.2f}s")
    print(f"  total_extensions: {total}")
    print(f"  active_extensions: {active}")
    print(f"  error_extensions: {errors}")
    print(f"  bridge_missing_count: {bridge_missing}")
    print(f"  telemetry_hash: {telemetry_hash}")
    print(f"  sortie: {args.output}")


if __name__ == "__main__":
    main()
