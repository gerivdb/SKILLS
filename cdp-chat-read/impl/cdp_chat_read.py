#!/usr/bin/env python3
"""
cdp_chat_read.py — Lecture de la réponse d'un chat web via CDP natif (port 9222).
Skill canonique : cdp-chat-read. Étape 3 du workflow chat playground.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

# Sélecteurs de réponse par chat type
RESPONSE_SELECTORS = {
    "gemini": ['model-response', '.markdown-main-panel', '.model-response-text', 'message-content'],
    "deepseek": ['[class*="message"]', '[class*="response"]', '[class*="markdown"]'],
    "qwen": ['[class*="message"]', '[class*="response"]', '[class*="markdown"]'],
}


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def read_response(ws_url: str, chat_type: str = "auto", timeout_sec: int = 60):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))

        res = await send_recv(ws, 2, "Runtime.evaluate", {
            "expression": "({url: location.href})",
            "returnByValue": True
        })
        url = res.get("result", {}).get("result", {}).get("value", {}).get("url", "")
        detected_type = _detect_type(url) if chat_type == "auto" else chat_type

        js_state = """
(() => {
  const selectors = ARG_SELECTORS;
  let best = null;
  for (const sel of selectors) {{
    try {{
      const els = document.querySelectorAll(sel);
      for (const el of els) {{
        const t = (el.innerText || '').trim();
        if (t.length > 0) {{
          if (!best || t.length > best.len) {{
            best = {{ sel, len: t.length, head: t.slice(0, 100), text: t }};
          }}
        }}
      }}
    }} catch(e) {{}}
  }}
  const banners = Array.from(document.querySelectorAll('section.gem-banner-container,.gem-banner-container,[role="dialog"]'))
    .filter(d => d.getBoundingClientRect().height > 0)
    .map(d => d.innerText.slice(0, 80));
  return {{ best, banners, url: location.href }};
}})()
""".replace("ARG_SELECTORS", json.dumps(RESPONSE_SELECTORS.get(detected_type, RESPONSE_SELECTORS["gemini"])))

        last_len = -1
        stable_count = 0
        full_text = ""

        for i in range(timeout_sec // 2):
            await asyncio.sleep(2)
            res = await send_recv(ws, 100 + i, "Runtime.evaluate", {
                "expression": js_state,
                "returnByValue": True
            })
            val = res.get("result", {}).get("result", {}).get("value", {})
            best = val.get("best")
            banners = val.get("banners", [])

            if banners:
                for b in banners:
                    print(f"  BANNER: {b[:80]}")

            if best and best.get("len", 0) > 0:
                current_len = best["len"]
                if current_len == last_len:
                    stable_count += 1
                else:
                    stable_count = 0
                    last_len = current_len
                    full_text = best.get("text", "")

                print(f"  poll{i} len={current_len} stable={stable_count}")

                if stable_count >= 2 and current_len > 300:
                    break
            else:
                print(f"  poll{i} aucune réponse détectée")

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        text_sha = hashlib.sha256(full_text.encode("utf-8")).hexdigest() if full_text else ""

        print("=== LECTURE RÉPONSE ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL           : {url}")
        print(f"Chat type     : {detected_type}")
        print(f"Longueur      : {len(full_text)} caractères")
        print(f"Hash SHA-256  : {text_sha}")
        print(f"Stabilité     : {stable_count} polls consécutifs")
        print(f"Statut        : {'ok' if full_text else 'no_response'}")

        if not full_text:
            sys.exit(1)

        print("=== LECTURE TERMINÉE ===")
        return {
            "timestamp": ts,
            "url": url,
            "chat_type": detected_type,
            "text_length": len(full_text),
            "text_sha256": text_sha,
            "text": full_text,
            "ok": True,
        }


def _detect_type(url: str) -> str:
    url = url.lower()
    if "gemini.google.com" in url:
        return "gemini"
    if "chat.deepseek.com" in url:
        return "deepseek"
    if "chat.qwen.ai" in url:
        return "qwen"
    return "auto"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_chat_read.py <ws_url> [chat_type] [timeout_sec]")
        sys.exit(1)
    ws_url = sys.argv[1]
    chat_type = sys.argv[2] if len(sys.argv) > 2 else "auto"
    timeout_sec = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    asyncio.run(read_response(ws_url, chat_type, timeout_sec))
