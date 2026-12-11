#!/usr/bin/env python3
"""
cdp_reloader.py — Connexion CDP au port 9222 et injection de rechargement d'extension.
Utilisé par le skill env2-extension-orchestrator pour forcer le rechargement
des service workers d'extension sans intervention HITL.
"""
import asyncio
import json
import sys
import urllib.request
import websockets
from typing import Optional

CDP_HTTP_URL = "http://127.0.0.1:9222"


def get_ws_debugger_url() -> str:
    """Récupère l'URL WebSocket du debugger depuis l'endpoint HTTP CDP."""
    with urllib.request.urlopen(f"{CDP_HTTP_URL}/json/version", timeout=5) as resp:
        data = json.loads(resp.read().decode())
    ws_url = data.get("webSocketDebuggerUrl")
    if not ws_url:
        raise RuntimeError("webSocketDebuggerUrl absent de la réponse CDP /json/version")
    return ws_url


async def get_targets(ws) -> list[dict]:
    """Récupère la liste des onglets/cibles disponibles via CDP."""
    await ws.send(json.dumps({"id": 1, "method": "Target.getTargets", "params": {}}))
    response = await ws.recv()
    data = json.loads(response)
    if "error" in data:
        raise RuntimeError(f"Erreur CDP Target.getTargets : {data['error']}")
    return data["result"]["targetInfos"]


async def inject_reload(ws, target_id: str) -> dict:
    """Injecte chrome.runtime.reload() dans le contexte de l'extension ciblée."""
    # Avec flatten=True, pas de sessionId nécessaire : Runtime.evaluate s'applique directement
    await ws.send(json.dumps({
        "id": 2,
        "method": "Target.attachToTarget",
        "params": {"targetId": target_id, "flatten": True}
    }))
    resp = await ws.recv()
    data = json.loads(resp)
    if "error" in data:
        raise RuntimeError(f"Erreur attachToTarget : {data['error']}")

    # Injecter le script de rechargement directement sur la connexion principale
    await ws.send(json.dumps({
        "id": 3,
        "method": "Runtime.evaluate",
        "params": {
            "expression": "chrome.runtime.reload()",
            "awaitPromise": True,
        },
    }))
    resp = await ws.recv()
    data = json.loads(resp)

    # Détacher
    await ws.send(json.dumps({
        "id": 4,
        "method": "Target.detachFromTarget",
        "params": {"targetId": target_id},
    }))
    await ws.recv()

    return data


async def find_extension_target(targets: list[dict], provider: str) -> Optional[str]:
    """Cherche une cible correspondant au provider spécifié."""
    for t in targets:
        title = t.get("title", "")
        url = t.get("url", "")
        if provider.lower() in title.lower() or provider.lower() in url.lower():
            return t["targetId"]
    return None


async def main(provider: str | None = None, force_all: bool = False) -> int:
    try:
        ws_url = get_ws_debugger_url()
        print(f"Connexion CDP : {ws_url}")
        async with websockets.connect(ws_url) as ws:
            targets = await get_targets(ws)
            print(f"Cibles trouvées : {len(targets)}")

            if force_all:
                for t in targets:
                    try:
                        result = await inject_reload(ws, t["targetId"])
                        print(f"Reload injecté sur {t['targetId']} : OK")
                    except Exception as e:
                        print(f"Erreur reload sur {t['targetId']} : {e}")
                return 0

            if provider:
                target_id = await find_extension_target(targets, provider)
                if not target_id:
                    print(f"Aucune cible trouvée pour le provider : {provider}")
                    print(f"Cibles disponibles : {[t.get('title', 'sans titre') for t in targets]}")
                    return 1
                result = await inject_reload(ws, target_id)
                print(f"Reload injecté sur {provider} ({target_id}) : OK")
                return 0

            for t in targets:
                print(f"  - {t['targetId']} | {t.get('title', 'sans titre')} | {t.get('url', 'N/A')}")
            return 0

    except ConnectionRefusedError:
        print("Erreur : Impossible de se connecter à http://127.0.0.1:9222. Chromium avec CDP n'est pas lancé.")
        return 1
    except Exception as e:
        print(f"Erreur inattendue : {e}")
        return 1


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="CDP Extension Reloader")
    parser.add_argument("--provider", type=str, help="Nom du provider (deepseek, gemini, qwen, keep)")
    parser.add_argument("--all", action="store_true", help="Recharger toutes les cibles")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(main(provider=args.provider, force_all=args.all)))
