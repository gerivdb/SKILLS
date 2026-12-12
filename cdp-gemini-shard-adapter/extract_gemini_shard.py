#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extract_gemini_shard.py — Skill cdp-gemini-shard-adapter
Extraction normalisée d'une conversation Gemini via CDP (Profil 2, port 9222).
Usage: python extract_gemini_shard.py [--conv-id <fragment>] [--out <fichier.json>] [--timeout <s>]

Contrat :
- Une seule passe par exécution (pas de boucle infinie, pas de polling bloquant).
- Lecture seule : aucune injection de message sans critère d'arret explicite.
- Hash SHA-256 calcule cote Python sur last_message_text.
- Produit un JSON normalise conforme au schema Shard Manager Supérieur.
"""

import argparse
import asyncio
import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timezone

import websockets

CDP_HOST = "127.0.0.1"
CDP_PORT = 9222
CDP_VERSION_URL = "http://" + CDP_HOST + ":" + str(CDP_PORT) + "/json/version"
CDP_LIST_URL = "http://" + CDP_HOST + ":" + str(CDP_PORT) + "/json/list"

# Selecteurs DOM valides empiriquement (Gemini, Profil 2 authentifie).
# Source de preuve : skill m3-cdp-gemini-dialog (CDP valide sur ENV2).
RESPONSE_SELECTOR = "div.response-content"
RESPONSE_SELECTOR_ALT = "div.markdown.markdown-main-panel"
TITLE_SELECTOR = "h1"


def http_get(url, timeout=5):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode())


def check_cdp_port():
    try:
        info = http_get(CDP_VERSION_URL, timeout=3)
        return True, info
    except Exception as e:
        return False, str(e)


def list_tabs():
    return http_get(CDP_LIST_URL, timeout=5)


def find_gemini_tab(tabs, conv_id=None):
    for t in tabs:
        title = t.get("title", "") or ""
        url = t.get("url", "") or ""
        if conv_id and conv_id in url:
            return t
        if "gemini.google.com" in url or "Gemini" in title:
            return t
    return None


def build_ws_url(tab_id):
    return "ws://" + CDP_HOST + ":" + str(CDP_PORT) + "/devtools/page/" + tab_id


async def cdp_send(ws, method, params=None, msg_id=1):
    msg = {"id": msg_id, "method": method, "params": params or {}}
    await ws.send(json.dumps(msg))
    while True:
        raw = await ws.recv()
        resp = json.loads(raw)
        if resp.get("id") == msg_id:
            return resp


async def evaluate_js(ws, expression, msg_id=1):
    await cdp_send(ws, "Runtime.enable", msg_id=msg_id)
    resp = await cdp_send(ws, "Runtime.evaluate", {
        "expression": expression,
        "returnByValue": True
    }, msg_id=msg_id + 1)
    result = resp.get("result", {}).get("result", {})
    return result.get("value", "")


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


async def extract_shard(conv_id=None, timeout=60):
    """Une seule passe d'extraction. Retourne un dict {'ok': bool, 'shard': dict|None, 'error': str|None}."""
    ok, info = check_cdp_port()
    if not ok:
        return {"ok": False, "error": "CDP_PORT_UNREACHABLE: " + info, "shard": None}

    tabs = list_tabs()
    tab = find_gemini_tab(tabs, conv_id)
    if not tab:
        return {"ok": False, "error": "GEMINI_TAB_NOT_FOUND", "shard": None}

    tab_id = tab["id"]
    ws_url = build_ws_url(tab_id)

    async with websockets.connect(ws_url, ping_interval=None) as ws:
        await cdp_send(ws, "Runtime.enable", msg_id=1)

        # Navigation vers l'app si aucun fragment de conversation fourni.
        if not conv_id:
            await cdp_send(ws, "Page.navigate", {"url": "https://gemini.google.com/app"}, msg_id=2)
            await asyncio.sleep(3)

        tab_url = tab.get("url", "")
        tab_title = tab.get("title", "")

        # Titre de la page via DOM (fallback sur le titre de l'onglet CDP).
        js_title = ("(function(){"
                    "const el=document.querySelector('" + TITLE_SELECTOR + "');"
                    "return el ? el.textContent : '';"
                    "})()")
        page_title = await evaluate_js(ws, js_title, msg_id=10)
        title = page_title or tab_title or "Gemini conversation"

        session_id = tab_id
        short_id = session_id[:12] if session_id else "unknown"

        # Dernier message (reponse assistant) via selecteurs DOM valides.
        js_last = ("(function(){"
                   "const els=document.querySelectorAll('" + RESPONSE_SELECTOR + "', '" + RESPONSE_SELECTOR_ALT + "');"
                   "if(els.length>0){return els[els.length-1].textContent || '';}"
                   "return '';"
                   "})()")
        last_message = await evaluate_js(ws, js_last, msg_id=20)

        status = "active" if last_message and len(last_message) > 0 else "closed"

    shard = {
        "playground": "gemini",
        "session_id": session_id,
        "short_id": short_id,
        "title": title,
        "url": tab_url,
        "last_message_text": last_message,
        "last_message_hash_sha256": sha256(last_message) if last_message else "",
        "status": status,
        "utc_extraction": datetime.now(timezone.utc).isoformat()
    }
    return {"ok": True, "shard": shard, "error": None}


def main():
    parser = argparse.ArgumentParser(description="Extraction normalisee shard Gemini via CDP")
    parser.add_argument("--conv-id", default=None, help="Fragment d'URL de conversation Gemini (optionnel)")
    parser.add_argument("--out", default=None, help="Fichier de sortie JSON (optionnel, sinon stdout)")
    parser.add_argument("--timeout", type=int, default=60, help="Timeout en secondes")
    args = parser.parse_args()

    result = asyncio.run(extract_shard(args.conv_id, args.timeout))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
