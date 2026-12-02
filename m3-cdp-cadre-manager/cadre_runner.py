#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cadre_runner.py — Runner borné pour l'invocation de llm-playground-cadre via CDP.
Gère le timeout et le plafond de 3 essais pour éviter les boucles infinies.
Conforme à git-atomic-commit et explicit-path-compliance.
"""
import asyncio
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from websockets.asyncio.client import connect
except ImportError:
    connect = None

CDP_BASE = "http://127.0.0.1:9222"
MAX_ATTEMPTS = 3  # Tâche 25: plafond de 3 essais
DEFAULT_TIMEOUT = 30  # secondes


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


async def cdp_call(ws, method: str, params: Optional[dict] = None, timeout: int = 10) -> dict:
    cid = 1
    msg = {"id": cid, "method": method}
    if params:
        msg["params"] = params
    await ws.send(json.dumps(msg))
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            resp_raw = await asyncio.wait_for(ws.recv(), timeout=2.0)
        except asyncio.TimeoutError:
            continue
        resp = json.loads(resp_raw)
        if resp.get("id") == cid:
            return resp
    raise TimeoutError(f"Pas de réponse CDP pour la méthode {method}")


async def run_cadre_cycle(session_id: str, playground: str, prompt_sha256: str, timeout: int = DEFAULT_TIMEOUT) -> dict:
    """Exécute un cycle de cadre CDP borné avec timeout et plafond de 3 essais."""
    if connect is None:
        return {
            "status": "error",
            "error": "module websockets non installé",
            "utc": utc_now(),
        }

    # Résoudre l'URL WS de l'onglet cible
    import urllib.request
    with urllib.request.urlopen(f"{CDP_BASE}/json/list", timeout=5) as r:
        tabs = json.loads(r.read().decode())

    ws_url = None
    for t in tabs:
        if t.get("id", "").startswith(playground[:12]):
            ws_url = t.get("webSocketDebuggerUrl")
            break

    if not ws_url:
        return {
            "status": "error",
            "error": f"Onglet CDP non trouvé pour {playground}",
            "utc": utc_now(),
        }

    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with connect(ws_url) as ws:
                await cdp_call(ws, "Runtime.enable")
                await cdp_call(ws, "DOM.enable")

                # Injecter le cadre (prompt_sha256 comme identifiant)
                inject_expr = f'''
                (() => {{
                    const sel = document.querySelector('[contenteditable="true"][role="textbox"]');
                    if (!sel) return 'NO_INPUT_FOUND';
                    sel.focus();
                    sel.textContent = 'Cadre M3 session={session_id} sha256={prompt_sha256}';
                    sel.dispatchEvent(new Event('input', {{bubbles: true}}));
                    return 'INJECTED';
                }})()
                '''
                resp = await cdp_call(ws, "Runtime.evaluate", {
                    "expression": inject_expr,
                    "returnByValue": True,
                    "awaitPromise": True
                }, timeout=timeout)
                result = resp.get("result", {}).get("result", {}).get("value", "UNKNOWN")

                # Entrée pour envoyer
                enter_expr = '''
                (() => {
                    const sel = document.querySelector('[contenteditable="true"][role="textbox"]');
                    if (!sel) return 'NO_INPUT_FOUND';
                    sel.focus();
                    const kd = new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true, cancelable: true});
                    const ku = new KeyboardEvent('keyup', {key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true, cancelable: true});
                    sel.dispatchEvent(kd);
                    sel.dispatchEvent(ku);
                    return 'ENTER_DISPATCHED';
                })()
                '''
                await cdp_call(ws, "Runtime.evaluate", {
                    "expression": enter_expr,
                    "returnByValue": True,
                    "awaitPromise": True
                }, timeout=timeout)

                return {
                    "status": "ok",
                    "session_id": session_id,
                    "playground": playground,
                    "prompt_sha256": prompt_sha256,
                    "inject_result": result,
                    "attempt": attempt,
                    "utc": utc_now(),
                }

        except Exception as e:
            last_error = str(e)
            if attempt < MAX_ATTEMPTS:
                await asyncio.sleep(1)  # Attente courte avant réessai
            continue

    return {
        "status": "error",
        "error": f"Échec après {MAX_ATTEMPTS} essais: {last_error}",
        "session_id": session_id,
        "playground": playground,
        "prompt_sha256": prompt_sha256,
        "utc": utc_now(),
    }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Runner borné pour cadre CDP M3 (tâche 25)")
    parser.add_argument("--session", required=True, help="ID de session")
    parser.add_argument("--playground", required=True, help="Nom du playground (gemini, qwen, deepseek)")
    parser.add_argument("--prompt-sha256", required=True, help="Hash SHA-256 du prompt")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="Timeout en secondes")
    parser.add_argument("--out", default=None, help="Fichier de rapport JSON de sortie")
    args = parser.parse_args()

    result = asyncio.run(run_cadre_cycle(args.session, args.playground, args.prompt_sha256, args.timeout))

    if args.out:
        out_dir = Path(args.out).parent
        if str(out_dir) and not out_dir.exists():
            out_dir.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"[T25] Cadre CDP {args.playground} : {result['status']} (essai {result.get('attempt', 'N/A')})")
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
