#!/usr/bin/env python3
"""
cdp_ext_shard_omnivision_list_shards.py — Liste les shards ENV6 via l'API HTTP de Shard Omnivision.
Skill canonique : cdp-ext-shard-omnivision-list-shards. Interface API HTTP :8243.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

API_URL = "http://127.0.0.1:8243/api/shards"


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def list_shards(ws_url: str):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
        await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

        res = await send_recv(ws, 3, "Runtime.evaluate", {
            "expression": "({url: location.href, readyState: document.readyState})",
            "returnByValue": True
        })
        state = res.get("result", {}).get("result", {}).get("value", {})
        url = state.get("url", "")

        js_fetch = f"""
(() => {{
  return fetch({json.dumps(API_URL)})
    .then(r => r.text())
    .then(t => ({{ ok: true, text: t, status: 200 }}))
    .catch(e => {{ ok: false, error: e.message }});
}})()
"""
        res = await send_recv(ws, 4, "Runtime.evaluate", {
            "expression": js_fetch,
            "returnByValue": True
        })
        result = res.get("result", {}).get("result", {}).get("value", {})

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        response_text = result.get("text", "")
        response_sha = hashlib.sha256(response_text.encode("utf-8")).hexdigest() if response_text else ""

        print("=== SHARD OMNIVISION - LIST SHARDS ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL API       : {API_URL}")
        print(f"URL onglet    : {url}")
        print(f"Statut API    : {result.get('ok')}")
        print(f"Hash SHA-256  : {response_sha}")
        print(f"Longueur      : {len(response_text)} caractères")
        if result.get("ok"):
            print("=== CORPS DE RÉPONSE ===")
            print(response_text[:2000])

        if not result.get("ok"):
            print(f"Erreur        : {result.get('error')}")
            sys.exit(1)

        print("=== EXÉCUTION TERMINÉE ===")
        return {
            "timestamp": ts,
            "api_url": API_URL,
            "onglet_url": url,
            "hash_sha256": response_sha,
            "longueur": len(response_text),
            "statut": "ok",
            "corps": response_text
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_ext_shard_omnivision_list_shards.py <ws_url>")
        sys.exit(1)
    ws_url = sys.argv[1]
    asyncio.run(list_shards(ws_url))
