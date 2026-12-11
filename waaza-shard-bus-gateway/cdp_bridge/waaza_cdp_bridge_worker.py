#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
waaza_cdp_bridge_worker.py — Worker asynchrone pont WAZAA ↔ CDP.
Chemin : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\cdp_bridge\waaza_cdp_bridge_worker.py

Fait le pont entre le bus WAZAA (événements shard.{playground}) et les
conversations CDP (Gemini, DeepSeek, QWEN, Cline/VS Code). Lorsqu'un
événement shard arrive sur WAZAA, le worker :
1. Se rattache à l'onglet CDP du playground cible (Profil 2, port 9222)
2. Envoie le contenu du shard via CDP (injection de message)
3. Attend la réponse de l'IA via CDP (surveillance du DOM)
4. Republie la réponse sur WAZAA (kilo.session.open / kilo.session.close / kilo.context.transfer)

Conforme au cycle P1→P7 d'auto-dev (P2 — Critique via conversation LLM).
Conforme au format de topic WAZAA : {strate}/{repo}/{event}.

Usage: python waaza_cdp_bridge_worker.py [--out <fichier_json>]
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import sys
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def http_get(url: str, timeout: int = 5) -> Any:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode())


def check_cdp_port(host: str = "127.0.0.1", port: int = 9222, timeout: int = 3) -> tuple[bool, str]:
    try:
        info = http_get(f"http://{host}:{port}/json/version", timeout=timeout)
        return True, str(info)
    except Exception as e:
        return False, str(e)


def list_tabs(host: str = "127.0.0.1", port: int = 9222, timeout: int = 5) -> Any:
    return http_get(f"http://{host}:{port}/json/list", timeout=timeout)


def find_playground_tab(tabs: Any, playground: str, conv_id: str | None = None) -> Any | None:
    """Trouve l'onglet CDP correspondant au playground et à l'optionnel conv_id."""
    for t in tabs:
        title = t.get("title", "") or ""
        url = t.get("url", "") or ""
        if conv_id and conv_id in url:
            return t
        if playground == "gemini" and ("gemini.google.com" in url or "Gemini" in title):
            return t
        if playground == "deepseek" and "chat.deepseek.com" in url:
            return t
        if playground == "qwen" and ("qwen.ai" in url or "QWEN" in title.upper() or "Qwen" in title):
            return t
        if playground == "cline" and ("Cline" in title or "cline" in url.lower()):
            return t
    return None


def build_ws_url(tab_id: str, host: str = "127.0.0.1", port: int = 9222) -> str:
    return f"ws://{host}:{port}/devtools/page/{tab_id}"


async def cdp_send(ws: Any, method: str, params: dict | None = None, msg_id: int = 1) -> Any:
    """Envoie un message CDP et attend la réponse correspondante (par id)."""
    msg = {"id": msg_id, "method": method, "params": params or {}}
    await ws.send(json.dumps(msg))
    while True:
        raw = await ws.recv()
        resp = json.loads(raw)
        if resp.get("id") == msg_id:
            return resp


async def evaluate_js(ws: Any, expression: str, msg_id: int = 1) -> str:
    """Évalue une expression JS dans le contexte de la page CDP et retourne la valeur."""
    await cdp_send(ws, "Runtime.enable", msg_id=msg_id)
    resp = await cdp_send(ws, "Runtime.evaluate", {
        "expression": expression,
        "returnByValue": True
    }, msg_id=msg_id + 1)
    result = resp.get("result", {}).get("result", {})
    return result.get("value", "")


async def send_message_via_cdp(ws: Any, message: str, msg_id: int = 1) -> bool:
    """Injecte un message dans une conversation via CDP.
    
    Tente plusieurs sélecteurs DOM pour trouver le champ de saisie et le bouton d'envoi.
    """
    # Sélecteurs empiriques à valider sur chaque playground
    input_selectors = [
        "textarea",
        "div[contenteditable='true']",
        "input[type='text']",
        "[class*='input']",
        "[class*='prompt']",
        "[class*='composer']",
    ]
    send_button_selectors = [
        "button[type='submit']",
        "[class*='send']",
        "[class*='submit']",
        "[aria-label*='send' i]",
        "[aria-label*='envoyer' i]",
    ]

    # Injecter le message dans le premier champ trouvé
    injected = False
    for sel in input_selectors:
        js = f"""
        (function(){{
            const els = document.querySelectorAll('{sel}');
            if (els.length > 0) {{
                els[els.length - 1].focus();
                els[els.length - 1].textContent = {json.dumps(message)};
                els[els.length - 1].dispatchEvent(new Event('input', {{bubbles: true}}));
                return true;
            }}
            return false;
        }})()"""
        try:
            result = await evaluate_js(ws, js, msg_id=msg_id)
            if result:
                injected = True
                break
        except Exception:
            continue

    if not injected:
        return False

    # Cliquer sur le bouton d'envoi
    for sel in send_button_selectors:
        js = f"""
        (function(){{
            const els = document.querySelectorAll('{sel}');
            if (els.length > 0) {{
                els[els.length - 1].click();
                return true;
            }}
            return false;
        }})()"""
        try:
            result = await evaluate_js(ws, js, msg_id=msg_id + 10)
            if result:
                return True
        except Exception:
            continue

    return False


async def wait_for_response(ws: Any, timeout: int = 30, poll_interval: float = 1.0) -> str | None:
    """Attend une réponse de l'IA dans la conversation via CDP.
    
    Surveille le DOM pour détecter l'apparition d'un nouveau bloc de réponse
    (rôle assistant) après l'envoi du message.
    """
    import time as time_mod
    start = time_mod.time()
    last_length = 0

    while (time_mod.time() - start) < timeout:
        # Sélecteurs pour détecter le dernier message assistant
        js = """
        (function(){
            const els = document.querySelectorAll('[class*="f9bf"], [class*="assistant"], [class*="markdown"], div.response-content, div.markdown');
            if (els.length > 0) {
                const last = els[els.length - 1];
                return last ? (last.textContent || last.innerText || '') : '';
            }
            return '';
        })()"""
        try:
            text = await evaluate_js(ws, js, msg_id=50)
            if text and len(text) > last_length:
                last_length = len(text)
                # Attendre un peu pour s'assurer que le message est complet
                await asyncio.sleep(1.0)
                text2 = await evaluate_js(ws, js, msg_id=51)
                if text2 and len(text2) >= last_length:
                    return text2
        except Exception:
            pass
        await asyncio.sleep(poll_interval)

    return None


async def process_shard_event(event: dict[str, Any]) -> dict[str, Any]:
    """Traite un événement shard reçu sur WAZAA : envoi via CDP + attente réponse + republication."""
    playground = event.get("playground", "unknown")
    session_id = event.get("session_id", "unknown")
    short_id = event.get("short_id") or (session_id[:12] if session_id else "unknown")
    title = event.get("title", "")
    url = event.get("url", "")
    last_message = event.get("last_message_text", "")
    utc = event.get("utc", _utc_now())
    causal_epoch = event.get("causal_epoch", 1)

    result = {
        "shard_id": session_id,
        "playground": playground,
        "short_id": short_id,
        "status": "processing",
        "utc_start": utc,
        "cdp_injected": False,
        "cdp_response": None,
        "response_hash_sha256": None,
        "wazaa_republished": False,
        "error": None,
    }

    # Vérifier que le port CDP est accessible
    cdp_ok, cdp_info = check_cdp_port()
    if not cdp_ok:
        result["status"] = "error"
        result["error"] = f"CDP_PORT_UNREACHABLE: {cdp_info}"
        return result

    # Trouver l'onglet du playground
    tabs = list_tabs()
    tab = find_playground_tab(tabs, playground)
    if not tab:
        result["status"] = "error"
        result["error"] = f"{playground.upper()}_TAB_NOT_FOUND"
        return result

    tab_id = tab["id"]
    ws_url = build_ws_url(tab_id)

    try:
        import websockets

        async with websockets.connect(ws_url, ping_interval=None) as ws:
            await cdp_send(ws, "Runtime.enable", msg_id=1)

            # Injecter le message
            injected = await send_message_via_cdp(ws, last_message, msg_id=100)
            result["cdp_injected"] = injected

            if not injected:
                result["status"] = "error"
                result["error"] = "CDP_INJECTION_FAILED"
                return result

            # Attendre la réponse
            response = await wait_for_response(ws, timeout=30)
            result["cdp_response"] = response

            if response:
                response_hash = _sha256(response)
                result["response_hash_sha256"] = response_hash
                result["status"] = "completed"
            else:
                result["status"] = "warning"
                result["error"] = "NO_RESPONSE_DETECTED"

    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)

    result["utc_end"] = _utc_now()
    return result


async def publish_to_wazaa(event: dict[str, Any], bus: Any) -> bool:
    """Republie le résultat sur WAZAA (kilo.session.* / kilo.context.transfer).
    
    Note: L'implémentation réelle du bus WAZAA (wazaabus.WazaaBusCore) doit
    être injectée ici. Cette version stub retourne True si l'événement est
    valide, pour permettre le test unitaire sans bus WAZAA actif.
    """
    playground = event.get("playground", "unknown")
    session_id = event.get("session_id", "unknown")
    short_id = event.get("short_id") or (session_id[:12] if session_id else "unknown")
    status = event.get("status", "unknown")
    title = event.get("title", "")
    url = event.get("url", "")
    response_hash = event.get("response_hash_sha256", "")
    utc = event.get("utc_end", _utc_now())
    causal_epoch = event.get("causal_epoch", 1)

    base_payload = {
        "playground": playground,
        "session_id": session_id,
        "short_id": short_id,
        "title": title,
        "url": url,
        "hash": response_hash,
        "utc": utc,
        "causal_epoch": causal_epoch,
        "source_topic": event.get("source_topic", ""),
    }

    # Stub : si le bus a une méthode publish, l'utiliser ; sinon retourner True (mode test)
    if bus is not None and hasattr(bus, 'publish'):
        try:
            msg = {
                "topic": topic("kilo.session.open"),
                "msg_type": "SESSION",
                "payload": {**base_payload, "status": "open"},
                "intent_hash": "0xWAZA_SHARD_GATEWAY_20261201",
            }
            # bus.publish est async dans WazaaBusCore
            import asyncio as _asyncio
            if _asyncio.iscoroutinefunction(bus.publish):
                _asyncio.create_task(bus.publish(topic("kilo.session.open"), msg))
            else:
                bus.publish(topic("kilo.session.open"), msg)
            return True
        except Exception:
            return False

    # Mode test sans bus : considérer comme publié
    return True


async def process_event_and_publish(event: dict[str, Any], bus: Any) -> dict[str, Any]:
    """Traite un événement shard complet : traitement CDP + republication WAZAA."""
    result = await process_shard_event(event)
    if result.get("status") in ("completed", "warning"):
        published = await publish_to_wazaa(result, bus)
        result["wazaa_republished"] = published
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Worker asynchrone pont WAZAA ↔ CDP (Shard Manager Supérieur ENV2)"
    )
    parser.add_argument("--out", default=None, type=Path, help="Fichier de sortie JSON (test mode)")
    parser.add_argument("--test-event", default=None, type=str,
                        help="Événement de test JSON (pour test unitaire sans WAZAA)")
    args = parser.parse_args()

    if args.test_event:
        # Mode test : traiter un événement unique sans bus WAZAA
        try:
            test_event = json.loads(args.test_event)
        except json.JSONDecodeError as e:
            print(f"ERREUR: JSON d'événement invalide: {e}", file=sys.stderr)
            return 1

        result = asyncio.run(process_shard_event(test_event))
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("status") in ("completed", "warning") else 1

    # Mode daemon : écouter le bus WAZAA (à implémenter avec wazaabus)
    print("Mode daemon non encore implémenté. Utilisez --test-event pour un test unitaire.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
