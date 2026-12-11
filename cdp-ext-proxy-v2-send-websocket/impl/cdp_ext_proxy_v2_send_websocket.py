#!/usr/bin/env python3
"""
cdp_ext_proxy_v2_send_websocket.py — Envoie un message via WebSocket local :8796 (proxy-v2).
Skill canonique : cdp-ext-proxy-v2-send-websocket. Interface WebSocket :8796.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

WS_LOCAL = "ws://localhost:8796"


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def send_websocket(ws_url: str, message: str):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
        await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

        res = await send_recv(ws, 3, "Runtime.evaluate", {
            "expression": "({url: location.href, readyState: document.readyState})",
            "returnByValue": True
        })
        state = res.get("result", {}).get("result", {}).get("value", {})
        url = state.get("url", "")

        js_ws = f"""
(() => {{
  return new Promise((resolve) => {{
    const ws = new WebSocket({json.dumps(WS_LOCAL)});
    ws.onopen = () => {{
      ws.send({json.dumps(message)});
      resolve({{ ok: true, sent: true }});
    }};
    ws.onerror = (e) => resolve({{ ok: false, error: 'WebSocket error' }});
    setTimeout(() => resolve({{ ok: false, error: 'Timeout' }}), 5000);
  }};
}})()
"""
        res = await send_recv(ws, 4, "Runtime.evaluate", {
            "expression": js_ws,
            "returnByValue": True
        })
        result = res.get("result", {}).get("result", {}).get("value", {})

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        message_sha = hashlib.sha256(message.encode("utf-8")).hexdigest()

        print("=== PROXY V2 - SEND WEBSOCKET ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL onglet    : {url}")
        print(f"WS local      : {WS_LOCAL}")
        print(f"Statut        : {result.get('ok')}")
        print(f"Hash SHA-256  : {message_sha}")
        print(f"Longueur      : {len(message)} caractères")
        if not result.get("ok"):
            print(f"Raison        : {result.get('error')}")
            sys.exit(1)

        print("=== ENVOI TERMINÉ ===")
        return {
            "timestamp": ts,
            "onglet_url": url,
            "ws_local": WS_LOCAL,
            "hash_sha256": message_sha,
            "longueur": len(message),
            "statut": "ok"
        }


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python cdp_ext_proxy_v2_send_websocket.py <ws_url> <message>")
        sys.exit(1)
    ws_url = sys.argv[1]
    message = sys.argv[2]
    asyncio.run(send_websocket(ws_url, message))
