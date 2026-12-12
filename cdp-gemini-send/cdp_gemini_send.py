#!/usr/bin/env python3
"""
cdp_gemini_send.py — Validation d'envoi d'un message Gemini via CDP natif (port 9222).
Clique sur le bouton d'envoi (send) après injection du texte dans l'input.
Conforme à la règle Absolute Portability.
"""
import asyncio
import json
import sys
import websockets


SEND_JS_TEMPLATE = """
(function() {
    var btns = Array.from(document.querySelectorAll('button, div[role="button"]'));
    for (var i = 0; i < btns.length; i++) {
        var b = btns[i];
        var aria = (b.getAttribute('aria-label') || '').toLowerCase();
        var title = (b.getAttribute('title') || '').toLowerCase();
        var text = (b.textContent || '').toLowerCase();
        if (aria.includes('send') || title.includes('send') || text.includes('send') ||
            aria.includes('envoyer') || title.includes('envoyer')) {
            if (!b.disabled) {
                b.click();
                return 'SEND_BUTTON_CLICKED';
            }
        }
    }
    return 'NO_SEND_BUTTON';
})();
"""


async def send(ws_url):
    """Valide l'envoi du message injecté dans Gemini via CDP."""
    async with websockets.connect(ws_url) as ws:
        await ws.send(json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {"expression": SEND_JS_TEMPLATE}
        }))
        res = json.loads(await ws.recv())
        value = res.get("result", {}).get("result", {}).get("value", str(res))
        print(f"[ENVOI] {value}")
        if "NO_SEND_BUTTON" in str(value):
            sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_gemini_send.py <ws_url>")
        sys.exit(1)
    ws_url = sys.argv[1]
    asyncio.run(send(ws_url))
