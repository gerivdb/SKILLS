#!/usr/bin/env python3
"""
cdp_gemini_read.py — Lecture DOM d'une conversation Gemini via CDP natif (port 9222).
Extrait la réponse ENV3 après le marqueur "Gemini a dit" et produit une preuve brute :
hash SHA-256, timestamp UTC, longueur.
Conforme à la règle Absolute Portability.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets


async def read(ws_url, wait_seconds=20):
    """Lit le DOM Gemini et produit une preuve brute de la réponse ENV3."""
    print(f"[ATTENTE] Lecture de la réponse ENV3 ({wait_seconds} s)...")
    await asyncio.sleep(wait_seconds)

    async with websockets.connect(ws_url, max_size=None) as ws:
        # Extraction ciblée: dernier model-response substantiel hors bannières Notebook
        js = r"""
(() => {
  const isBanner = (el) => !!el.closest('section.gem-banner-container, .gem-banner-container');
  const responses = Array.from(document.querySelectorAll('model-response'));
  for (let i = responses.length - 1; i >= 0; i--) {
    const r = responses[i];
    const panel = r.querySelector('.markdown-main-panel, .model-response-text, message-content');
    const text = (panel ? panel.innerText : r.innerText || '').trim();
    if (!text || text.length < 30) continue;
    if (isBanner(r) || isBanner(panel)) continue;
    if (text.includes('retrieve relevant chunks') || text.includes('list notebooks')) continue;
    return {text, idx: i, total: responses.length};
  }
  return {text: document.body.innerText || '', idx: -1, total: responses.length};
})()
"""
        await ws.send(json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {"expression": js, "returnByValue": True}
        }))
        res = json.loads(await ws.recv())
        value = res.get("result", {}).get("result", {}).get("value", {})
        env3_response = (value.get("text") or "").strip()
        if not env3_response:
            print("[AUCUN TEXTE] La page est vide ou non accessible.")
            sys.exit(0)

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        sha = hashlib.sha256(env3_response.encode("utf-8")).hexdigest()

        print("=== PREUVE BRUTE ENV3 ===")
        print(f"Timestamp UTC : {ts}")
        print(f"Hash SHA-256  : {sha}")
        print(f"Longueur      : {len(env3_response)} caractères")
        print(f"ModelResponse : {value.get('idx')}/{value.get('total')}")
        print()
        print("=== TEXTE BRUT ===")
        print(env3_response)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_gemini_read.py <ws_url> [wait_seconds]")
        sys.exit(1)
    ws_url = sys.argv[1]
    wait_seconds = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    asyncio.run(read(ws_url, wait_seconds))
