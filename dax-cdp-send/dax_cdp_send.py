#!/usr/bin/env python3
"""
dax_cdp_send.py — Envoi de message via CDP à une conversation chat (Gemini, DeepSeek, Qwen...).
Transport CDP générique sur 127.0.0.1:9222. Sélecteur DOM spécifique par interface.
Usage : python dax_cdp_send.py "<message>" [--interface gemini] [--target <fragment>]
Lit la réponse dans le DOM, affiche hash SHA-256 + horodatage UTC.
"""
import argparse
import json
import sys
import urllib.request
import websocket
import time
import hashlib
from datetime import datetime, timezone

CDP = "http://127.0.0.1:9222"
TARGET_URL_FRAGMENT = "dc74e7b18d0c7f05"

# Sélecteurs DOM par interface de chat.
# Chaque entrée définit : input_selector (champ de saisie).
INTERFACES = {
    "gemini": {
        "input_selector": '[aria-label="Saisissez un prompt pour Gemini"]',
    },
    "deepseek": {
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
    },
    "qwen": {
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
    },
    "generic": {
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
    },
}


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def find_target_tab(target_fragment=TARGET_URL_FRAGMENT):
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    for t in tabs:
        if target_fragment in t.get("url", ""):
            return t
    return None


class CDPSession:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
        self.cid = [0]

    def send(self, method, params={}):
        self.cid[0] += 1
        cid = self.cid[0]
        self.ws.send(json.dumps({"id": cid, "method": method, "params": params}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == cid:
                return r

    def close(self):
        self.ws.close()


def _build_js(selector_json, template):
    """Construit une expression JS avec le sélecteur correctement échappé."""
    return template.replace("%SEL%", selector_json)


def get_field(cdp, input_selector):
    selector_json = json.dumps(input_selector)
    template = '''
    (() => {
        const el = document.querySelector(%SEL%);
        return el ? el.textContent : null;
    })()
    '''
    r = cdp.send("Runtime.evaluate", {
        "expression": _build_js(selector_json, template),
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", "")


def inject_message(cdp, message, input_selector):
    selector_json = json.dumps(input_selector)
    msg_json = json.dumps(message, ensure_ascii=False)
    template = '''
    (() => {
        const el = document.querySelector(%SEL%);
        if (!el) return null;
        el.focus();
        el.textContent = %MSG%;
        el.dispatchEvent(new Event('input', {bubbles: true}));
        return el.textContent;
    })()
    '''
    js = _build_js(selector_json, template).replace("%MSG%", msg_json)
    r = cdp.send("Runtime.evaluate", {
        "expression": js,
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", "")


def simulate_enter(cdp, input_selector):
    selector_json = json.dumps(input_selector)
    template = '''
    (() => {
        const el = document.querySelector(%SEL%);
        if (!el) return false;
        const event = new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true});
        el.dispatchEvent(event);
        return true;
    })()
    '''
    cdp.send("Runtime.evaluate", {
        "expression": _build_js(selector_json, template),
        "returnByValue": True,
        "awaitPromise": True
    })


def get_texts(cdp):
    r = cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const texts = [];
            let node;
            while (node = walker.nextNode()) {
                const t = node.textContent.trim();
                if (t.length > 10) texts.push(t);
            }
            return texts;
        })()
        ''',
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", [])


def main():
    parser = argparse.ArgumentParser(description="Envoi CDP à une conversation chat via onglet cible")
    parser.add_argument("message", nargs="?", help="Message à envoyer")
    parser.add_argument(
        "--interface", "-i",
        choices=list(INTERFACES.keys()),
        default="gemini",
        help='Interface de chat cible (défaut: gemini). Choix: %s' % ", ".join(INTERFACES.keys()),
    )
    parser.add_argument(
        "--target", "-t",
        default=TARGET_URL_FRAGMENT,
        help='Fragment d\'URL de la conversation cible (défaut: "%s")' % TARGET_URL_FRAGMENT,
    )
    args = parser.parse_args()

    if not args.message:
        print('Usage: python dax_cdp_send.py "<message>" [--interface <gemini|deepseek|qwen|generic>] [--target <fragment>]')
        return 1

    interface = args.interface
    input_selector = INTERFACES[interface]["input_selector"]
    message = args.message

    # Cadre fixe en 4 points pour chaque message HITL vers Gemini
    framed_message = (
        "1. CONTEXTE: KiloCode/ENV2 (HP Z600, CDP 127.0.0.1:9222, Profil 2)\n"
        "2. ACTION: envoi message HITL via CDP pour lecture DOM et verification\n"
        "3. PREUVE: hash SHA-256 + horodatage UTC de la reponse Gemini attendue\n"
        "4. MESSAGE: %s"
    ) % message
    t0 = time.perf_counter()

    tab = find_target_tab(args.target)
    if not tab:
        print("ERREUR: onglet cible introuvable")
        return 1
    t1 = time.perf_counter()
    print("[%s] Onglet trouve: %d ms" % (now_utc(), round((t1 - t0) * 1000)))

    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    cdp.send("Runtime.enable", {})
    cdp.send("DOM.enable", {})

    before = get_field(cdp, input_selector)
    print("[%s] Champ avant: length=%d" % (now_utc(), len(before)))

    injected = inject_message(cdp, framed_message, input_selector)
    print("[%s] Message injecte: length=%d" % (now_utc(), len(injected)))

    simulate_enter(cdp, input_selector)
    t_sent = time.perf_counter()
    print("[%s] Entree simulee - message envoye" % now_utc())

    # Attendre la réponse, vérifier toutes les 2s, max 30s
    last_texts = set(get_texts(cdp))
    t_reply = None
    reply_text = None
    deadline = time.time() + 30
    while time.time() < deadline:
        time.sleep(2)
        current_texts = set(get_texts(cdp))
        new_texts = current_texts - last_texts
        if new_texts:
            for t in new_texts:
                if any(k in t.upper() for k in ["OUI", "NON", "CONFIRM", "REÇU", "RECU", "MESSAGE"]):
                    t_reply = time.perf_counter()
                    reply_text = t.strip()
                    break
            if t_reply:
                break
        last_texts = current_texts

    t_total = time.perf_counter() - t0

    print("[%s] Temps injection+envoi: %d ms" % (now_utc(), round((t_sent - t0) * 1000)))
    if t_reply:
        print("[%s] Temps attente reponse: %d ms" % (now_utc(), round((t_reply - t_sent) * 1000)))
        print("[%s] Temps total: %d ms" % (now_utc(), round(t_total * 1000)))
        print("Reponse %s: %s" % (interface, reply_text[:500]))
        h = hashlib.sha256(reply_text.encode("utf-8")).hexdigest()
        print("Hash SHA-256: %s" % h)
        print("Horodatage UTC: %s" % now_utc())
        print("BOUCLE HOTL FERMEE : envoi + lecture de la reponse")
    else:
        print("[%s] Temps total (sans reponse): %d ms" % (now_utc(), round(t_total * 1000)))
        print("Aucune reponse de %s détectée dans les 30s" % interface)
        print("BOUCLE HOTL PAS FERMÉE")

    cdp.close()
    return 0


if __name__ == "__main__":
    exit(main())
