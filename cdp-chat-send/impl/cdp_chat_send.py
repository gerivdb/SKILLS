#!/usr/bin/env python3
"""
cdp_chat_send.py — Clic sur le bouton "Envoyer" d'un chat web via CDP natif (port 9222).
Skill canonique : cdp-chat-send. Étape 2 du workflow chat playground.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

# Sélecteurs statiques par chat type
STATIC_SELECTORS = {
    "gemini": 'button[aria-label="Envoyer un message"]',
    "deepseek": 'button[aria-label*="Envoyer"], button[aria-label*="Send"]',
    "qwen": 'button[aria-label*="Envoyer"], button[aria-label*="Send"]',
}


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def click_send(ws_url: str, chat_type: str = "auto"):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))

        # Vérifier l'URL
        res = await send_recv(ws, 2, "Runtime.evaluate", {
            "expression": "({url: location.href})",
            "returnByValue": True
        })
        url = res.get("result", {}).get("result", {}).get("value", {}).get("url", "")
        detected_type = _detect_type(url) if chat_type == "auto" else chat_type

        # JS de clic avec tentative statique puis fallback dynamique
        static_sel = STATIC_SELECTORS.get(detected_type, "")
        js_click = f"""
(() => {{
  const staticSel = {json.dumps(static_sel)};
  // Tentative statique
  if (staticSel) {{
    const btn = document.querySelector(staticSel);
    if (btn && !btn.disabled && btn.offsetParent !== null) {{
      btn.click();
      return {{ok:true, selector: staticSel, type:'static'}};
    }}
  }}
  // Fallback dynamique : scanner tous les boutons visibles non désactivés
  const btns = Array.from(document.querySelectorAll('button, div[role="button"], a[role="button"]'));
  for (const b of btns) {{
    const t = (b.innerText||'').toLowerCase().trim();
    const aria = (b.getAttribute('aria-label')||'').toLowerCase();
    const rect = b.getBoundingClientRect();
    if (rect.width > 0 && rect.height > 0 && !b.disabled && !b.getAttribute('aria-disabled')) {{
      if (t.includes('envoyer') || t.includes('send') || aria.includes('envoyer') || aria.includes('send')) {{
        b.click();
        return {{ok:true, text:(b.innerText||'').trim(), aria:b.getAttribute('aria-label'), type:'dynamic_text'}};
      }}
    }}
  }}
  // Dernier recours : tout bouton visible non désactivé (hors "Mise à niveau" / "Upgrade")
  for (const b of btns) {{
    const t = (b.innerText||'').trim();
    const rect = b.getBoundingClientRect();
    if (rect.width > 0 && rect.height > 0 && !b.disabled && !b.getAttribute('aria-disabled')) {{
      const low = t.toLowerCase();
      if (low !== 'mise à niveau' && low !== 'upgrade' && low !== 'free') {{
        b.click();
        return {{ok:true, text:t, type:'dynamic_fallback'}};
      }}
    }}
  }}
  return {{ok:false, reason:'no_send_button_found'}};
}})()
"""
        res = await send_recv(ws, 5, "Runtime.evaluate", {
            "expression": js_click,
            "returnByValue": True
        })
        result = res.get("result", {}).get("result", {}).get("value", {})

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        print("=== ENVOI PROMPT ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL           : {url}")
        print(f"Chat type     : {detected_type}")
        print(f"Statut        : {result.get('ok')}")
        if result.get("selector"):
            print(f"Sélecteur     : {result.get('selector')}")
        if result.get("type"):
            print(f"Type          : {result.get('type')}")
        if not result.get("ok"):
            print(f"Raison        : {result.get('reason')}")

        if not result.get("ok"):
            sys.exit(1)

        print("=== ENVOI TERMINÉ ===")
        return {
            "timestamp": ts,
            "url": url,
            "chat_type": detected_type,
            "ok": True,
            "selector": result.get("selector"),
            "type": result.get("type"),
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
        print("Usage: python cdp_chat_send.py <ws_url> [chat_type]")
        sys.exit(1)
    ws_url = sys.argv[1]
    chat_type = sys.argv[2] if len(sys.argv) > 2 else "auto"
    asyncio.run(click_send(ws_url, chat_type))
