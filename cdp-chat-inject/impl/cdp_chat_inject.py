#!/usr/bin/env python3
"""
cdp_chat_inject.py — Injection de prompt dans un chat web via CDP natif (port 9222).
Skill canonique : cdp-chat-inject. Étape 1 du workflow chat playground.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

# Sélecteurs par chat type (découverts empiriquement via CDP/DOM)
SELECTORS = {
    "gemini": [
        'div[aria-label="Saisissez un prompt pour Gemini"]',
        'rich-textarea div[contenteditable="true"]',
        '.ql-editor',
        'div[contenteditable="true"]',
    ],
    "deepseek": [
        'div[contenteditable="true"]',
        'textarea',
    ],
    "qwen": [
        'textarea.message-input-textarea',
        'div[contenteditable="true"]',
        'textarea',
    ],
}


def detect_chat_type(url: str) -> str:
    url = url.lower()
    if "gemini.google.com" in url:
        return "gemini"
    if "chat.deepseek.com" in url:
        return "deepseek"
    if "chat.qwen.ai" in url:
        return "qwen"
    return "auto"


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def inject_prompt(ws_url: str, prompt: str, chat_type: str = "auto"):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
        await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

        # Vérifier l'état de la page
        res = await send_recv(ws, 3, "Runtime.evaluate", {
            "expression": "({url: location.href, readyState: document.readyState})",
            "returnByValue": True
        })
        state = res.get("result", {}).get("result", {}).get("value", {})
        url = state.get("url", "")
        detected_type = detect_chat_type(url) if chat_type == "auto" else chat_type

        # Choisir le sélecteur
        selectors = SELECTORS.get(detected_type, SELECTORS["gemini"])

        # Construire le JS d'injection qui tente chaque sélecteur
        selectors_json = json.dumps(selectors)
        js_inject = f"""
(() => {{
  const selectors = {selectors_json};
  let input = null;
  let usedSelector = null;
  for (const sel of selectors) {{
    try {{
      const el = document.querySelector(sel);
      if (el && el.offsetParent !== null) {{
        input = el;
        usedSelector = sel;
        break;
      }}
    }} catch(e) {{}}
  }}
  if (!input) return {{ok:false, reason:'no_input', selectors:{selectors_json}}};
  input.focus();
  input.textContent = {json.dumps(prompt)};
  input.dispatchEvent(new Event('input', {{bubbles:true}}));
  input.dispatchEvent(new Event('change', {{bubbles:true}}));
  return {{ok:true, selector: usedSelector, url: location.href}};
}})()
"""
        res = await send_recv(ws, 4, "Runtime.evaluate", {
            "expression": js_inject,
            "returnByValue": True
        })
        result = res.get("result", {}).get("result", {}).get("value", {})

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        prompt_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

        print("=== INJECTION PROMPT ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL           : {result.get('url', url)}")
        print(f"Chat type     : {detected_type}")
        print(f"Sélecteur     : {result.get('selector')}")
        print(f"Hash SHA-256  : {prompt_sha}")
        print(f"Longueur      : {len(prompt)} caractères")
        print(f"Statut        : {result.get('ok')}")

        if not result.get("ok"):
            print(f"Raison        : {result.get('reason')}")
            sys.exit(1)

        print("=== INJECTION TERMINÉE ===")
        return {
            "timestamp": ts,
            "url": result.get("url", url),
            "chat_type": detected_type,
            "selector": result.get("selector"),
            "prompt_sha256": prompt_sha,
            "prompt_length": len(prompt),
            "ok": True,
        }


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python cdp_chat_inject.py <ws_url> <prompt> [chat_type]")
        sys.exit(1)
    ws_url = sys.argv[1]
    prompt = sys.argv[2]
    chat_type = sys.argv[3] if len(sys.argv) > 3 else "auto"
    asyncio.run(inject_prompt(ws_url, prompt, chat_type))
