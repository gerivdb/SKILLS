#!/usr/bin/env python3
"""
inject_gemini_env3.py — Injection unique dans une conversation Gemini dédiée via CDP natif (port 9222).
Zéro Playwright. Une connexion WebSocket pour l'injection, une pour la lecture.
Conforme à l'économie d'API : pas de polling, pas de requêtes répétées.
Conforme à la règle Absolute Portability : ressources adjacentes localisées via Path(__file__).parent.
VALIDATION D'ENVOI : le texte n'est pas seulement injecté dans l'input, il est réellement
transmis via le bouton d'envoi de Gemini.
PROGRESSION : le script poursuit sur une conversation existante. Il n'en crée jamais de nouvelle
sauf si aucune cible Gemini n'est joignable sur le port 9222.
MODE LECTURE SEULE : --read-only saute l'injection, gère le dialogue Notebook et lit le DOM.
"""
import argparse
import asyncio
import json
import sys
import urllib.request
import websockets
from pathlib import Path

WS_URL = None


def discover_gemini_target():
    """Récupère la target CDP dont l'URL contient gemini.google.com sur le port 9222."""
    global WS_URL
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=5) as resp:
        targets = json.loads(resp.read().decode("utf-8"))
    for t in targets:
        if "gemini.google.com" in t.get("url", ""):
            WS_URL = t["webSocketDebuggerUrl"]
            return t
    return None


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

NOTEBOOK_AUTH_JS = """
(function() {
    var btns = Array.from(document.querySelectorAll('button, div[role="button"]'));
    for (var i = 0; i < btns.length; i++) {
        var t = (btns[i].textContent || '').toLowerCase();
        if (t.includes('autoriser') || t.includes('allow') || t.includes('accepter') || t.includes('ok')) {
            btns[i].click();
            return 'NOTEBOOK_AUTH_CLICKED';
        }
    }
    return 'NO_NOTEBOOK_AUTH_BUTTON';
})();
"""


async def cdp_eval(expression):
    """Se connecte en WebSocket à la target Gemini et évalue une expression JS."""
    async with websockets.connect(WS_URL) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expression}}))
        res = json.loads(await ws.recv())
        return res


async def handle_notebook_auth():
    """Gère le dialogue d'autorisation Gemini Notebook (clic sur 'Autoriser' / 'Allow')."""
    res = await cdp_eval(NOTEBOOK_AUTH_JS)
    value = res.get("result", {}).get("result", {}).get("value", str(res))
    print(f"[NOTEBOOK AUTH] {value}")
    if "CLICKED" in str(value):
        await asyncio.sleep(2)


async def inject(message, wait_seconds, read_only=False):
    """Injecte le message dans Gemini, valide l'envoi, attend, puis lit le DOM.
    Ne crée jamais de nouvelle conversation : poursuit sur la cible existante."""
    if not read_only:
        # 1. Injecter le texte dans l'input
        res = await cdp_eval(INJECT_JS_TEMPLATE.replace("MESSAGE_PLACEHOLDER", json.dumps(message)))
        value = res.get("result", {}).get("result", {}).get("value", str(res))
        print(f"[INJECTION] {value}")
        if "NO_INPUT_FOUND" in str(value):
            print("[ERREUR] Aucun champ de saisie trouvé.")
            sys.exit(1)

        # 2. Attendre que React enregistre le texte et active le bouton send
        await asyncio.sleep(2)

        # 3. Valider l'envoi : cliquer le bouton d'envoi
        res = await cdp_eval(SEND_JS_TEMPLATE)
        value = res.get("result", {}).get("result", {}).get("value", str(res))
        print(f"[ENVOI] {value}")
        if "NO_SEND_BUTTON" in str(value):
            print("[ATTENTION] Aucun bouton d'envoi trouvé — tentative de soumission via Entrée sur l'input.")
            await cdp_eval("""
            (function() {
                var sel = ['div.ql-editor', 'textarea', '[role="textbox"]', 'div[contenteditable="true"]'];
                var input = null;
                for (var i = 0; i < sel.length; i++) {
                    input = document.querySelector(sel[i]);
                    if (input) break;
                }
                if (!input) return 'NO_INPUT_FOR_ENTER';
                var ke = new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', bubbles: true});
                input.dispatchEvent(ke);
                return 'ENTER_DISPATCHED';
            })();
            """)
            await asyncio.sleep(1)
    else:
        print("[READ-ONLY] Pas d'injection — lecture directe de la conversation existante.")

    # 4. Gérer le dialogue d'autorisation Gemini Notebook si présent
    await handle_notebook_auth()

    print(f"[ATTENTE] Lecture de la reponse ENV3 ({wait_seconds} s)...")
    await asyncio.sleep(wait_seconds)

    read_res = await cdp_eval("document.body.innerText")
    text = read_res.get("result", {}).get("result", {}).get("value", "")
    if not text:
        print("[AUCUN TEXTE] La page est vide ou non accessible.")
        sys.exit(0)

    tail = text[-5000:] if len(text) > 5000 else text
    print("--- RÉPONSE ENV3 (extrait) ---")
    print(tail)


async def main(message, wait_seconds, read_only=False):
    """Découvre une cible Gemini existante et injecte le message.
    Ne crée jamais de nouvel onglet sauf si aucune cible n'est joignable."""
    target = discover_gemini_target()
    if not target:
        print("[ERREUR] Aucune cible Gemini joignable sur 127.0.0.1:9222.")
        sys.exit(1)
    print(f"[OK] Cible Gemini existante : {target['id']} | {target.get('url')}")

    await inject(message, wait_seconds, read_only)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Injecte un message dans Gemini dédié via CDP 9222 (vrai profil 2)")
    parser.add_argument("--message", dest="message", default="", help="Message à injecter (optionnel en mode --read-only)")
    parser.add_argument("--wait", dest="wait_seconds", type=int, default=20, help="Secondes d'attente après injection (défaut: 20)")
    parser.add_argument("--read-only", dest="read_only", action="store_true", help="Lecture seule : pas d'injection, juste clic Notebook + lecture DOM")
    args = parser.parse_args()

    asyncio.run(main(args.message, args.wait_seconds, args.read_only))
