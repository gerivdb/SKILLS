#!/usr/bin/env python3
"""
cdp_deepseek_navigate.py — Navigation et lecture de DeepSeek Chat via CDP natif (port 9222).
URL canonique : https://chat.deepseek.com/
Accès exclusivement via Chromium Profil 2 authentifié. Aucun CLI ni GitHub direct sur chat.deepseek.com.
Surface privée — authentification requise.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

DEEPSEEK_URL = "https://chat.deepseek.com/"


async def send_recv(ws, msg_id, method, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def navigate_to_deepseek(ws_url):
    """Navigue vers DeepSeek et extrait l'état de la page via CDP."""
    async with websockets.connect(ws_url, max_size=None) as ws:
        await send_recv(ws, 1, "Runtime.enable")
        await send_recv(ws, 2, "Page.enable")

        # Naviguer vers l'URL canonique
        js_nav = f"""
        (() => {{
            window.location.href = {json.dumps(DEEPSEEK_URL)};
            return 'NAVIGATING_TO_DEEPSEEK';
        }})()
        """
        res = await send_recv(ws, 3, "Runtime.evaluate", {"expression": js_nav, "returnByValue": True})
        val = res.get("result", {}).get("result", {}).get("value", str(res))
        print(f"[NAV] {val}")
        await asyncio.sleep(5)

        # Extraire l'état pour preuve (URL, titre, authentification)
        js_state = """
        (() => {
            const isLogin = /login|signin|auth/.test(location.pathname) ||
                            document.querySelector('button[type="submit"], form[action*="login"], input[type="password"]');
            return {
                url: location.href,
                title: document.title,
                readyState: document.readyState,
                hasDeepseek: /chat\.deepseek\.com/.test(location.href),
                likelyLoginPage: !!isLogin
            };
        })()
        """
        res = await send_recv(ws, 4, "Runtime.evaluate", {"expression": js_state, "returnByValue": True})
        state = res.get("result", {}).get("result", {}).get("value", {})
        print(f"[STATE] {json.dumps(state, ensure_ascii=False)}")

        # Extraire le texte visible principal (premier scan)
        js_text = """
        (() => {
            const main = document.querySelector('main, [role="main"], .chat-container, .app-container') || document.body;
            const text = (main.innerText || '').trim();
            return { len: text.length, head: text.slice(0, 200) };
        })()
        """
        res = await send_recv(ws, 5, "Runtime.evaluate", {"expression": js_text, "returnByValue": True})
        text_info = res.get("result", {}).get("result", {}).get("value", {})
        print(f"[TEXT] {json.dumps(text_info, ensure_ascii=False)}")

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        url = state.get("url", DEEPSEEK_URL)
        proof_payload = f"{ts}|{url}|{json.dumps(text_info, ensure_ascii=False)}"
        sha = hashlib.sha256(proof_payload.encode("utf-8")).hexdigest()

        print("=== PREUVE DEEPSEEK ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL           : {url}")
        print(f"SHA-256       : {sha}")
        print(f"Titre         : {state.get('title')}")
        print(f"Prêt DeepSeek : {state.get('hasDeepseek')}")
        print(f"Page login    : {state.get('likelyLoginPage')}")

        return state.get("hasDeepseek", False) and not state.get("likelyLoginPage", False)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_deepseek_navigate.py <ws_url>")
        sys.exit(1)
    ws_url = sys.argv[1]
    success = asyncio.run(navigate_to_deepseek(ws_url))
    sys.exit(0 if success else 1)
