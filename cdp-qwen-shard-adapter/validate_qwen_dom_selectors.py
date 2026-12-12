#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_qwen_dom_selectors.py — Validation empirique des sélecteurs DOM QWEN.
Chemin : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-qwen-shard-adapter\validate_qwen_dom_selectors.py

Valide empiriquement les sélecteurs DOM déclarés dans extract_qwen_shard.py
sur l'interface QWEN réelle via CDP (Profil 2, port 9222), en une seule passe.

Usage: python validate_qwen_dom_selectors.py [--conv-id <fragment>] [--out <fichier_json>]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def find_qwen_tab(tabs: Any, conv_id: str | None = None) -> Any | None:
    for t in tabs:
        title = t.get("title", "") or ""
        url = t.get("url", "") or ""
        if conv_id and conv_id in url:
            return t
        if "qwen.ai" in url or "QWEN" in title.upper() or "Qwen" in title:
            return t
    return None


async def validate_selectors(
    conv_id: str | None = None,
    timeout: int = 60,
) -> dict[str, Any]:
    """Valide empiriquement les sélecteurs DOM QWEN via CDP."""
    import websockets

    ok, info = check_cdp_port()
    if not ok:
        return {
            "ok": False,
            "error": f"CDP_PORT_UNREACHABLE: {info}",
            "utc": _utc_now(),
        }

    tabs = list_tabs()
    tab = find_qwen_tab(tabs, conv_id)
    if not tab:
        return {
            "ok": False,
            "error": "QWEN_TAB_NOT_FOUND",
            "utc": _utc_now(),
        }

    tab_id = tab["id"]
    ws_url = f"ws://127.0.0.1:9222/devtools/page/{tab_id}"

    selectors_to_test = [
        ".markdown",
        ".response",
        "[class*='message']",
        "[class*='chat']",
    ]

    results = []

    async with websockets.connect(ws_url, ping_interval=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable", "params": {}}))
        # Attend la réponse
        while True:
            raw = await ws.recv()
            resp = json.loads(raw)
            if resp.get("id") == 1:
                break

        for selector in selectors_to_test:
            js = (
                "(function(){"
                f"const els=document.querySelectorAll('{selector}');"
                "return {count: els.length, firstText: els[0] ? els[0].textContent : ''};"
                "})()"
            )
            await ws.send(json.dumps({
                "id": 2,
                "method": "Runtime.evaluate",
                "params": {"expression": js, "returnByValue": True},
            }))
            while True:
                raw = await ws.recv()
                resp = json.loads(raw)
                if resp.get("id") == 2:
                    break
            result = resp.get("result", {}).get("result", {})
            results.append({
                "selector": selector,
                "count": result.get("value", {}).get("count", 0) if isinstance(result.get("value"), dict) else 0,
                "has_elements": bool(result.get("value", {}).get("count", 0) if isinstance(result.get("value"), dict) else 0),
            })

    all_valid = all(r["has_elements"] for r in results)

    return {
        "ok": True,
        "tab_id": tab_id,
        "tab_url": tab.get("url", ""),
        "selectors_tested": results,
        "all_selectors_valid": all_valid,
        "utc_validation": _utc_now(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validation empirique des sélecteurs DOM QWEN via CDP"
    )
    parser.add_argument("--conv-id", default=None, help="Fragment d'URL QWEN (optionnel)")
    parser.add_argument("--timeout", type=int, default=60, help="Timeout en secondes")
    parser.add_argument("--out", default=None, type=Path, help="Fichier de sortie JSON")
    args = parser.parse_args()

    result = asyncio.run(validate_selectors(args.conv_id, args.timeout))

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
