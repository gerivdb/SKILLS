#!/usr/bin/env python3
"""
cdp_ext_dom_bridge_inject_prompt.py — Injecte un prompt via DOMBridgeAPI (postMessage).
Skill canonique : cdp-ext-dom-bridge-inject-prompt. Interface postMessage extension DOM Bridge.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def inject_prompt(ws_url: str, prompt: str):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
        await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

        res = await send_recv(ws, 3, "Runtime.evaluate", {
            "expression": "({url: location.href, readyState: document.readyState})",
            "returnByValue": True
        })
        state = res.get("result", {}).get("result", {}).get("value", {})
        url = state.get("url", "")

        js_inject = f"""
(() => {{
  if (window.DOMBridgeAPI && window.DOMBridgeAPI.injectPrompt) {{
    window.DOMBridgeAPI.injectPrompt({json.dumps(prompt)});
    return {{ ok: true, via: 'DOMBridgeAPI.injectPrompt' }};
  }} else {{
    return {{ ok: false, reason: 'DOMBridgeAPI not loaded' }};
  }}
}})()
"""
        res = await send_recv(ws, 4, "Runtime.evaluate", {
            "expression": js_inject,
            "returnByValue": True
        })
        result = res.get("result", {}).get("result", {}).get("value", {})

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        prompt_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

        print("=== DOM BRIDGE - INJECT PROMPT ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL onglet    : {url}")
        print(f"Statut        : {result.get('ok')}")
        print(f"Via           : {result.get('via')}")
        print(f"Hash SHA-256  : {prompt_sha}")
        print(f"Longueur      : {len(prompt)} caractères")
        if not result.get("ok"):
            print(f"Raison        : {result.get('reason')}")
            sys.exit(1)

        print("=== INJECTION TERMINÉE ===")
        return {
            "timestamp": ts,
            "onglet_url": url,
            "hash_sha256": prompt_sha,
            "longueur": len(prompt),
            "statut": "ok",
            "via": result.get("via")
        }


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python cdp_ext_dom_bridge_inject_prompt.py <ws_url> <prompt>")
        sys.exit(1)
    ws_url = sys.argv[1]
    prompt = sys.argv[2]
    asyncio.run(inject_prompt(ws_url, prompt))
