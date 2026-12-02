#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
frame_playground_llm.py — Cadre un playground LLM via CDP pour obtenir des réponses formatées avec variables.

Conformité :
- rule-dom-empiricism : aucun sélecteur supposé, inspection DOM préalable
- rule-verbatim-fidelity : texte restitué intégralement avec hash SHA-256
- explicit-path-compliance : chemins absolus uniquement
- powershell-native-stderr : EAP=Continue autour des appels natifs (si appelé depuis PS)
- BDCP : aucun push, mode local uniquement

Usage:
    python frame_playground_llm.py --playground <gemini|qwen|deepseek|all> --cadre <fichier.txt> [--out <rapport.json>]
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

try:
    from websockets.asyncio.client import connect
except ImportError:
    connect = None

# Import WAZAA (même chemin que le daemon waaza_shard_bus_gateway.py)
WAZAA_SRC_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src"
try:
    sys.path.insert(0, WAZAA_SRC_PATH)
    from bus.wazaabus import WazaaBusCore, WazaaMessage, MessageType  # noqa: E402
    _WAZAA_AVAILABLE = True
except Exception:
    _WAZAA_AVAILABLE = False

CDP_BASE = "http://127.0.0.1:9222"
CONFIG_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\llm-playground-cadre\cadre_playgrounds.yaml"
OUTPUT_DIR = r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\llm-playground-cadre\preuves"
WAZAA_STRATE = "L4-TOOLS"
WAZAA_REPO = "SKILLS"
WAZAA_INTENT_HASH = "0xWAZA_SHARD_GATEWAY_20261201"

CDP_ID = 0


def next_id() -> int:
    global CDP_ID
    CDP_ID += 1
    return CDP_ID


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def resolve_ws_url(cdp_id_or_prefix: str) -> Optional[str]:
    """Résout l'URL WebSocket de debug depuis un ID CDP complet ou un préfixe."""
    try:
        with urllib.request.urlopen(f"{CDP_BASE}/json/list", timeout=5) as r:
            tabs = json.loads(r.read().decode("utf-8"))
        for t in tabs:
            if t.get("id", "").startswith(cdp_id_or_prefix):
                return t.get("webSocketDebuggerUrl")
    except Exception:
        pass
    return None


def load_config(path: str) -> Dict[str, Any]:
    if yaml is None:
        print("[ERREUR] PyYAML non installé. Installez avec: pip install pyyaml")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


async def cdp_call(ws, method: str, params: Optional[dict] = None, timeout: int = 10) -> dict:
    cid = next_id()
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
    raise TimeoutError(f"Pas de réponse CDP pour l'id {cid} (méthode {method})")


async def discover_input(ws) -> Optional[str]:
    """Découvre le sélecteur d'input de saisie (rule-dom-empiricism)."""
    probe = """
    (() => {
        const results = [];
        const selectors = [
            '[contenteditable="true"][role="textbox"]',
            'textarea',
            'input[type="text"]',
            '[role="textbox"]',
            'div[contenteditable="true"]'
        ];
        for (const sel of selectors) {
            try {
                document.querySelectorAll(sel).forEach(el => {
                    const rect = el.getBoundingClientRect();
                    if (rect.width > 0 && rect.height > 0) {
                        results.push({
                            selector: sel,
                            tag: el.tagName,
                            aria: el.getAttribute('aria-label') || '',
                            placeholder: el.getAttribute('placeholder') || '',
                            pos: {x: Math.round(rect.x), y: Math.round(rect.y)}
                        });
                    }
                });
            } catch {}
        }
        return results;
    })()
    """
    resp = await cdp_call(ws, "Runtime.evaluate", {"expression": probe, "returnByValue": True})
    candidates = resp.get("result", {}).get("result", {}).get("value", [])
    if candidates:
        # Retourner le premier candidat visible avec aria-label contenant 'prompt' ou 'message'
        for c in candidates:
            if "prompt" in c.get("aria", "").lower() or "message" in c.get("aria", "").lower():
                return c["selector"]
        return candidates[0]["selector"]
    return None


async def discover_response(ws) -> Optional[str]:
    """Découvre le sélecteur des blocs de réponse assistant."""
    probe = """
    (() => {
        const results = [];
        const selectors = [
            '[class*="message"]',
            '[class*="Message"]',
            '[class*="assistant"]',
            '[class*="model-turn"]',
            '[class*="conversation-container"]'
        ];
        for (const sel of selectors) {
            try {
                document.querySelectorAll(sel).forEach(el => {
                    const rect = el.getBoundingClientRect();
                    if (rect.width > 0 && rect.height > 0 && el.innerText && el.innerText.trim().length > 0) {
                        results.push({
                            selector: sel,
                            tag: el.tagName,
                            cls: el.className || '',
                            text_preview: el.innerText.trim().substring(0, 80),
                            pos: {x: Math.round(rect.x), y: Math.round(rect.y)}
                        });
                    }
                });
            } catch {}
        }
        return results;
    })()
    """
    resp = await cdp_call(ws, "Runtime.evaluate", {"expression": probe, "returnByValue": True})
    candidates = resp.get("result", {}).get("result", {}).get("value", [])
    if candidates:
        return candidates[0]["selector"]
    return None


async def inject_and_send(ws, text: str) -> str:
    """Injecte le texte dans l'input et envoie (Entrée)."""
    escaped = json.dumps(text, ensure_ascii=False)
    expr = f"""
    (() => {{
        const t = {escaped};
        const sel = document.querySelector('[contenteditable="true"][role="textbox"]');
        if (!sel) return 'NO_INPUT_FOUND';
        sel.focus();
        sel.textContent = '';
        sel.textContent = t;
        sel.dispatchEvent(new Event('input', {{bubbles: true}}));
        sel.dispatchEvent(new Event('change', {{bubbles: true}}));
        const kd = new KeyboardEvent('keydown', {{key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true, cancelable: true}});
        const ku = new KeyboardEvent('keyup', {{key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true, cancelable: true}});
        sel.dispatchEvent(kd);
        sel.dispatchEvent(ku);
        return 'INJECTED_AND_SENT_' + t.length;
    }})()
    """
    resp = await cdp_call(ws, "Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
    return resp.get("result", {}).get("result", {}).get("value", "UNKNOWN")


async def read_responses(ws, response_selector: str, before_count: int) -> List[dict]:
    """Lit les nouveaux blocs de réponse après envoi."""
    probe = f"""
    (() => {{
        const results = [];
        document.querySelectorAll('{response_selector}').forEach(el => {{
            const rect = el.getBoundingClientRect();
            const visible = rect.width > 0 && rect.height > 0;
            if (visible && el.innerText && el.innerText.trim().length > 0) {{
                results.push({{
                    tag: el.tagName,
                    cls: el.className || '',
                    text: el.innerText.trim(),
                    pos: {{x: Math.round(rect.x), y: Math.round(rect.y)}}
                }});
            }}
        }});
        return results.sort((a, b) => b.pos.y - a.pos.y);
    }})()
    """
    resp = await cdp_call(ws, "Runtime.evaluate", {"expression": probe, "returnByValue": True})
    all_msgs = resp.get("result", {}).get("result", {}).get("value", [])
    # Retourner seulement les nouveaux (après before_count)
    return all_msgs[: max(0, len(all_msgs) - before_count)] if before_count < len(all_msgs) else all_msgs


async def publish_wazaa_shard_event(
    playground: str,
    session_id: str,
    responses: List[dict],
    cadre_sha256: str,
    url: str,
) -> dict:
    """Publie chaque réponse sur le bus WAZAA avec un topic par playground.
    
    Topic : {STRATE}/{REPO}/shard.{playground}
    Conforme au format attendu par waaza_shard_bus_gateway.py
    """
    if not _WAZAA_AVAILABLE:
        return {"published": False, "reason": "WAZAA modules non disponibles"}

    bus = WazaaBusCore()
    short_id = session_id[:12] if session_id else "unknown"
    published = []
    errors = []

    for idx, resp in enumerate(responses):
        text = resp.get("text", "")
        response_hash = sha256(text)
        causal_epoch = 1  # premiere publication, epoch 1

        payload = {
            "playground": playground,
            "session_id": session_id,
            "short_id": short_id,
            "status": "active",
            "title": f"Réponse {playground} - cadre {cadre_sha256[:8]}",
            "url": url,
            "last_message_hash": response_hash,
            "utc": utc_now(),
            "causal_epoch": causal_epoch,
            "source_topic": f"llm-playground-cadre:{playground}",
            "response_index": idx,
            "response_text": text,
        }

        topic_name = f"{WAZAA_STRATE}/{WAZAA_REPO}/shard.{playground}"
        msg = WazaaMessage(
            topic=topic_name,
            msg_type=MessageType.ACTION,
            payload=payload,
            intent_hash=WAZAA_INTENT_HASH,
        )
        try:
            await bus.publish(topic_name, msg)
            published.append({
                "topic": topic_name,
                "response_index": idx,
                "hash": response_hash,
                "utc": payload["utc"],
            })
        except Exception as e:
            errors.append({"response_index": idx, "error": str(e)})

    return {"published": len(published), "errors": errors, "details": published}


async def frame_playground(name: str, cfg: dict, cadre_text: str, out_path: Optional[str], publish_wazaa: bool = False) -> dict:
    result: Dict[str, Any] = {
        "playground": name,
        "utc_send": utc_now(),
        "cadre_sha256": sha256(cadre_text),
        "cdp_id": cfg.get("cdp_id"),
        "url": cfg.get("url"),
        "status": "error",
        "error": None,
        "input_selector": None,
        "response_selector": None,
        "responses": [],
        "utc_receive": None,
    }

    if connect is None:
        result["error"] = "module websockets non installé"
        return result

    cdp_id = cfg.get("cdp_id")
    if not cdp_id:
        result["error"] = f"cdp_id non défini pour {name} (playground en statut planned)"
        return result

    ws_url = resolve_ws_url(cdp_id)
    if not ws_url:
        result["error"] = f"Impossible de résoudre l'URL WebSocket CDP pour {name} (cdp_id={cdp_id})"
        return result

    try:
        async with connect(ws_url) as ws:
            await cdp_call(ws, "Runtime.enable")
            await cdp_call(ws, "DOM.enable")

            # Découvrir ou utiliser le sélecteur configuré
            input_sel = cfg.get("input_selector")
            if not input_sel:
                input_sel = await discover_input(ws)
            result["input_selector"] = input_sel

            response_sel = cfg.get("response_selector")
            if not response_sel:
                response_sel = await discover_response(ws)
            result["response_selector"] = response_sel

            if not input_sel:
                result["error"] = "Aucun sélecteur d'input trouvé"
                return result

            # Compter les messages avant envoi
            before_count = 0
            if response_sel:
                probe = f"""
                (() => {{
                    const els = document.querySelectorAll('{response_sel}');
                    let n = 0;
                    els.forEach(el => {{
                        const r = el.getBoundingClientRect();
                        if (r.width > 0 && r.height > 0 && el.innerText && el.innerText.trim().length > 0) n++;
                    }});
                    return n;
                }})()
                """
                resp = await cdp_call(ws, "Runtime.evaluate", {"expression": probe, "returnByValue": True})
                before_count = resp.get("result", {}).get("result", {}).get("value", 0)

            # Injecter et envoyer
            inject_result = await inject_and_send(ws, cadre_text)
            result["inject_result"] = inject_result

            # Attendre la réponse
            await asyncio.sleep(5)

            # Lire les réponses
            responses = []
            if response_sel:
                responses = await read_responses(ws, response_sel, before_count)
            result["responses"] = responses
            result["utc_receive"] = utc_now()
            result["status"] = "ok" if responses else "sent_no_response"

            # Publication WAZAA : une balise par playground
            if publish_wazaa and responses:
                session_id = f"{name}-{utc_now().replace(':', '-').replace('.', '-')}"
                wazaa_result = await publish_wazaa_shard_event(
                    playground=name,
                    session_id=session_id,
                    responses=responses,
                    cadre_sha256=sha256(cadre_text),
                    url=cfg.get("url", ""),
                )
                result["wazaa_publish"] = wazaa_result

    except Exception as e:
        result["error"] = str(e)

    # Écrire le rapport individuel
    if out_path:
        out_dir = Path(out_path).parent
        if str(out_dir) and not out_dir.exists():
            out_dir.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Cadre un playground LLM via CDP avec variables")
    parser.add_argument("--playground", required=True, help="Nom du playground (gemini, qwen, deepseek, all)")
    parser.add_argument("--cadre", required=True, help="Fichier contenant le cadre avec variables")
    parser.add_argument("--out", default=None, help="Fichier de rapport JSON de sortie")
    parser.add_argument("--config", default=CONFIG_PATH, help="Fichier de configuration des playgrounds")
    parser.add_argument("--publish-wazaa", action="store_true", help="Publier les reponses sur le bus WAZAA (balise par playground)")
    args = parser.parse_args()

    config = load_config(args.config)
    playgrounds = config.get("playgrounds", {})

    with open(args.cadre, "r", encoding="utf-8") as f:
        cadre_text = f.read()

    targets: List[str] = []
    if args.playground == "all":
        targets = [name for name, p in playgrounds.items() if p.get("status") == "active"]
    elif args.playground in playgrounds:
        targets = [args.playground]
    else:
        print(f"[ERREUR] Playground '{args.playground}' non trouvé dans la configuration")
        print(f"  Disponibles : {list(playgrounds.keys())}")
        return 1

    results = []
    for name in targets:
        cfg = playgrounds[name]
        out = None
        if args.out:
            stem = Path(args.out).stem
            suffix = Path(args.out).suffix
            out = str(Path(args.out).parent / f"{stem}_{name}{suffix}") if Path(args.out).parent != Path(".") else f"{stem}_{name}{suffix}"
        print(f"[FRAME] Cadre du playground '{name}' (cdp_id={cfg.get('cdp_id')})...")
        res = asyncio.run(frame_playground(name, cfg, cadre_text, out, publish_wazaa=args.publish_wazaa))
        results.append(res)
        print(f"[FRAME] Statut : {res['status']} | Réponses : {len(res['responses'])} | Erreur : {res['error']}")

    # Rapport agrégé
    aggregate = {
        "utc": utc_now(),
        "cadre_sha256": sha256(cadre_text),
        "cadre_fichier": args.cadre,
        "playgrounds": results,
    }

    agg_out = args.out or str(Path(OUTPUT_DIR) / f"rapport_cadre_{datetime.now().strftime('%Y%m%d%H%M%S')}.json")
    out_dir = Path(agg_out).parent
    if str(out_dir) and not out_dir.exists():
        out_dir.mkdir(parents=True, exist_ok=True)
    with open(agg_out, "w", encoding="utf-8") as f:
        json.dump(aggregate, f, ensure_ascii=False, indent=2)

    print(f"\n[FRAME] Rapport agrégé écrit : {agg_out}")
    print(f"[FRAME] {sum(1 for r in results if r['status'] == 'ok')}/{len(results)} playground(s) avec réponse(s)")

    return 0 if all(r["status"] in ("ok", "sent_no_response") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
