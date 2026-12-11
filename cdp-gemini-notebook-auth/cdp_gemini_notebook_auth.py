#!/usr/bin/env python3
"""
cdp_gemini_notebook_auth.py — Gestion du dialogue d'autorisation Gemini Notebook via CDP natif (port 9222).
Clique sur le bouton 'Autoriser' du dialogue 'Let Gemini use retrieve relevant chunks from Gemini Notebook'.
Conforme à la règle Absolute Portability.
Élément identifié via CDP/DOM :
  conteneur   : section.gem-banner-container.ng-star-inserted (visible, w≈668,h≈36)
  bouton      : button.mat-mdc-button-base.mat-tonal-button.mat-unthemed
              texte exactement "Autoriser" (ou "Allow"), pas disabled, offsetParent !== null
              jslog "329111;track:generic_click,impression" (Autoriser) / "329110;..." (Refuser)
"""
import asyncio
import json
import sys
import websockets


NOTEBOOK_AUTH_JS = """
(function() {
    // Scoped : uniquement les boutons à l'intérieur d'une bannière Gemini Notebook visible.
    var banners = Array.from(document.querySelectorAll('section.gem-banner-container, .gem-banner-container'));
    var candidateBtns = [];
    banners.forEach(function(b) {
        var r = b.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) return;
        Array.from(b.querySelectorAll('button')).forEach(function(btn) {
            var br = btn.getBoundingClientRect();
            if (br.width <= 0 || br.height <= 0) return;
            if (btn.disabled || btn.getAttribute('aria-disabled') === 'true') return;
            candidateBtns.push(btn);
        });
    });
    // 1. correspondance exacte : 'Autoriser' ou 'Allow'
    for (var i = 0; i < candidateBtns.length; i++) {
        var t = (candidateBtns[i].textContent || '').trim();
        if (t === 'Autoriser' || t === 'Allow') {
            candidateBtns[i].click();
            return 'NOTEBOOK_AUTH_CLICKED_AUTORISER';
        }
    }
    // 2. fallback : sous-chaîne (insensible à la casse)
    for (var i = 0; i < candidateBtns.length; i++) {
        var tl = (candidateBtns[i].textContent || '').toLowerCase().trim();
        if (tl.includes('autoriser') || tl.includes('allow') || tl.includes('accepter')) {
            candidateBtns[i].click();
            return 'NOTEBOOK_AUTH_CLICKED_SUBSTR';
        }
    }
    // 3. dernier recours : tout bouton visible et activé d'une bannière (fermeture forcée)
    for (var i = 0; i < candidateBtns.length; i++) {
        var b = candidateBtns[i];
        var tl = (b.textContent || '').toLowerCase().trim();
        if (tl.length > 0 && tl.length < 40) {
            b.click();
            return 'NOTEBOOK_AUTH_CLICKED_LASTRESORT';
        }
    }
    return 'NO_NOTEBOOK_AUTH_BUTTON';
})();
"""


async def handle_notebook_auth(ws_url):
    """Gère le dialogue d'autorisation Gemini Notebook via CDP."""
    async with websockets.connect(ws_url) as ws:
        await ws.send(json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {"expression": NOTEBOOK_AUTH_JS}
        }))
        res = json.loads(await ws.recv())
        value = res.get("result", {}).get("result", {}).get("value", str(res))
        print(f"[NOTEBOOK AUTH] {value}")
        if "CLICKED" in str(value):
            await asyncio.sleep(3)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_gemini_notebook_auth.py <ws_url>")
        sys.exit(1)
    ws_url = sys.argv[1]
    asyncio.run(handle_notebook_auth(ws_url))
