#!/usr/bin/env python3
"""
dax_cdp_send.py — Script fixe et réutilisable pour envoyer un message à Gemini via CDP.
Usage : python dax_cdp_send.py "<message>"
Lit la réponse dans le DOM, affiche hash SHA-256 + horodatage UTC.
Délai envoi → lecture < 10 s.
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


def get_field(cdp):
    r = cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const el = document.querySelector('[aria-label="Saisissez un prompt pour Gemini"]');
            return el ? el.textContent : null;
        })()
        ''',
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", "")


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
    parser = argparse.ArgumentParser(description="Envoi CDP à Gemini via onglet cible")
    parser.add_argument("message", nargs="?", help="Message à envoyer")
    parser.add_argument(
        "--target", "-t",
        default=TARGET_URL_FRAGMENT,
        help='Fragment d\'URL de la conversation cible (défaut: "%s")' % TARGET_URL_FRAGMENT,
    )
    args = parser.parse_args()

    if not args.message:
        print('Usage: python dax_cdp_send.py "<message>" [--target <fragment>]')
        return 1

    message = args.message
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

    before = get_field(cdp)
    print("[%s] Champ avant: length=%d" % (now_utc(), len(before)))

    msg_json = json.dumps(message, ensure_ascii=False)
    cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const el = document.querySelector('[aria-label="Saisissez un prompt pour Gemini"]');
            el.focus();
            el.textContent = MESSAGE_PLACEHOLDER;
            el.dispatchEvent(new Event('input', {bubbles: true}));
            return el.textContent;
        })()
        '''.replace("MESSAGE_PLACEHOLDER", msg_json),
        "returnByValue": True,
        "awaitPromise": True
    })
    injected = get_field(cdp)
    print("[%s] Message injecte: length=%d" % (now_utc(), len(injected)))

    cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const el = document.querySelector('[aria-label="Saisissez un prompt pour Gemini"]');
            const event = new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true});
            el.dispatchEvent(event);
            return true;
        })()
        ''',
        "returnByValue": True,
        "awaitPromise": True
    })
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
        print("Reponse Gemini: %s" % reply_text[:500])
        h = hashlib.sha256(reply_text.encode("utf-8")).hexdigest()
        print("Hash SHA-256: %s" % h)
        print("Horodatage UTC: %s" % now_utc())
        print("BOUCLE HOTL FERMEE : envoi + lecture de la reponse")
    else:
        print("[%s] Temps total (sans reponse): %d ms" % (now_utc(), round(t_total * 1000)))
        print("Aucune reponse de Gemini détectée dans les 30s")
        print("BOUCLE HOTL PAS FERMÉE")

    cdp.close()
    return 0


if __name__ == "__main__":
    exit(main())
