#!/usr/bin/env python3
"""
cdp_gemini_inject.py — Injection de texte dans l'input Gemini via CDP natif (port 9222).
Mode attach-only. Le texte est placé dans l'input mais pas envoyé (rôle de cdp-gemini-send).
Conforme à la règle Absolute Portability.
"""
import asyncio
import json
import sys
import websockets


INJECT_JS_TEMPLATE = """
(function() {
    var sel = ['div.ql-editor', 'textarea', '[role="textbox"]', 'div[contenteditable="true"]'];
    var input = null;
    for (var i = 0; i < sel.length; i++) {
        input = document.querySelector(sel[i]);
        if (input) break;
    }
    if (!input) return 'NO_INPUT_FOUND';
    input.focus();
    if (input.isContentEditable) {
        input.textContent = MESSAGE_PLACEHOLDER;
    } else {
        input.value = MESSAGE_PLACEHOLDER;
    }
    input.dispatchEvent(new Event('input', {bubbles: true}));
    input.dispatchEvent(new Event('change', {bubbles: true}));
    return 'TEXT_INJECTED_IN_INPUT';
})();
"""


async def inject(ws_url, message):
    """Injecte le message dans l'input Gemini via CDP."""
    async with websockets.connect(ws_url) as ws:
        await ws.send(json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {"expression": INJECT_JS_TEMPLATE.replace("MESSAGE_PLACEHOLDER", json.dumps(message))}
        }))
        res = json.loads(await ws.recv())
        value = res.get("result", {}).get("result", {}).get("value", str(res))
        print(f"[INJECTION] {value}")
        if "NO_INPUT_FOUND" in str(value):
            sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python cdp_gemini_inject.py <ws_url> <message>")
        sys.exit(1)
    ws_url = sys.argv[1]
    message = sys.argv[2]
    asyncio.run(inject(ws_url, message))
