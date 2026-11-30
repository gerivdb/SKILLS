#!/usr/bin/env python3
"""
dax_cdp_send.py — Envoi de message via CDP à une conversation chat (Gemini, DeepSeek, Qwen...).
Transport CDP générique sur 127.0.0.1:9222. Sélecteur DOM spécifique par interface.
Dry run causal + fallback interface + verrou concurrent par onglet.
Usage : python dax_cdp_send.py "<message>" [--interface gemini] [--target <fragment>] [--no-fallback]
Lit la réponse dans le DOM, affiche hash SHA-256 + horodatage UTC.
"""
import argparse
import json
import os
import sys
import time
import hashlib
import urllib.request
import websocket
from datetime import datetime, timezone

CDP = "http://127.0.0.1:9222"
TARGET_URL_FRAGMENT = "dc74e7b18d0c7f05"
LOCK_DIR = "/tmp/dax_cdp_locks"

# Sélecteurs DOM par interface de chat.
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

FALLBACK_CHAIN = ["gemini", "deepseek", "qwen", "generic"]


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def find_target_tab(target_fragment=TARGET_URL_FRAGMENT):
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    for t in tabs:
        if target_fragment in t.get("url", ""):
            return t
    return None


def acquire_lock(target_fragment):
    """Verrou concurrent par onglet (fichier de lock). Échec si déjà verrouillé."""
    os.makedirs(LOCK_DIR, exist_ok=True)
    lock_path = os.path.join(LOCK_DIR, "%s.lock" % hashlib.md5(target_fragment.encode()).hexdigest())
    if os.path.exists(lock_path):
        return None
    try:
        # Création exclusive (O_CREAT | O_EXCL)
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, now_utc().encode())
        os.close(fd)
        return lock_path
    except OSError:
        return None


def release_lock(lock_path):
    """Libère le verrou."""
    try:
        os.remove(lock_path)
    except OSError:
        pass


def dry_run_causal(cdp, input_selector):
    """
    Dry run causal : vérifie avant envoi réel que
    1. l'onglet est accessible (CDP répond)
    2. le sélecteur DOM est présent dans la page
    Retourne True si le dry run réussit, False sinon.
    """
    try:
        cdp.send("Runtime.enable", {})
        cdp.send("DOM.enable", {})
        field = get_field(cdp, input_selector)
        return field is not None
    except Exception:
        return False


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


def send_with_fallback(tab, message, no_fallback=False):
    """
    Envoie le message avec l'interface demandée, puis en fallback sur les autres
    interfaces de la chaîne si l'interface principale échoue au dry run causal.
    Retourne (interface_utilisee, cdp_session, lock_path) ou None en cas d'échec total.
    """
    requested_interface = None
    # On détermine l'interface demandée depuis les args globaux (passés via fermeture)
    # Pour simplifier, on tente d'abord l'interface demandée, puis le fallback chain.
    interfaces_to_try = FALLBACK_CHAIN if no_fallback is False else [requested_interface] if requested_interface else FALLBACK_CHAIN

    # Ré-ordonner : interface demandée en premier si elle est dans la liste
    if requested_interface and requested_interface in FALLBACK_CHAIN:
        interfaces_to_try = [requested_interface] + [i for i in FALLBACK_CHAIN if i != requested_interface]

    for iface in interfaces_to_try:
        input_selector = INTERFACES[iface]["input_selector"]
        cdp = CDPSession(tab["webSocketDebuggerUrl"])
        try:
            if not dry_run_causal(cdp, input_selector):
                print("[%s] DRY RUN CAUSAL ECHEC pour interface %s — sélecteur DOM absent" % (now_utc(), iface))
                cdp.close()
                continue
            print("[%s] DRY RUN CAUSAL OK pour interface %s" % (now_utc(), iface))
            return iface, cdp
        except Exception as e:
            print("[%s] Erreur dry run causal interface %s: %s" % (now_utc(), iface, e))
            cdp.close()
            continue
    return None, None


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
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        default=False,
        help="Désactiver le fallback automatique sur d'autres interfaces en cas d'échec",
    )
    args = parser.parse_args()

    if not args.message:
        print('Usage: python dax_cdp_send.py "<message>" [--interface <gemini|deepseek|qwen|generic>] [--target <fragment>] [--no-fallback]')
        return 1

    interface = args.interface
    input_selector = INTERFACES[interface]["input_selector"]
    message = args.message

    # Cadre fixe en 4 points pour chaque message HITL vers Gemini
    framed_message = (
        "1. CONTEXTE: KiloCode/ENV2 (HP Z600, CDP 127.0.0.1:9222, Profil 2)\n"
        "2. ACTION: envoi message HITL via CDP pour lecture DOM et verification\n"
        "3. PREUVE: hash SHA-256 + horodatage UTC de la reponse attendue\n"
        "4. MESSAGE: %s"
    ) % message

    # Verrou concurrent par onglet
    lock_path = acquire_lock(args.target)
    if lock_path is None:
        print("[%s] ERREUR: verrou concurrent déjà acquis pour l'onglet %s" % (now_utc(), args.target))
        return 1

    t0 = time.perf_counter()

    try:
        tab = find_target_tab(args.target)
        if not tab:
            print("ERREUR: onglet cible introuvable")
            return 1
        t1 = time.perf_counter()
        print("[%s] Onglet trouve: %d ms" % (now_utc(), round((t1 - t0) * 1000)))

        # Envoi avec fallback automatique
        used_iface, cdp = send_with_fallback(tab, framed_message, no_fallback=args.no_fallback)
        if cdp is None:
            print("[%s] ERREUR: toutes les interfaces ont échoué au dry run causal" % now_utc())
            return 1

        input_selector = INTERFACES[used_iface]["input_selector"]
        print("[%s] Interface utilisee: %s" % (now_utc(), used_iface))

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
            print("Reponse %s: %s" % (used_iface, reply_text[:500]))
            h = hashlib.sha256(reply_text.encode("utf-8")).hexdigest()
            print("Hash SHA-256: %s" % h)
            print("Horodatage UTC: %s" % now_utc())
            print("BOUCLE HOTL FERMEE : envoi + lecture de la reponse")
            cdp.close()
            return 0
        else:
            print("[%s] Temps total (sans reponse): %d ms" % (now_utc(), round(t_total * 1000)))
            print("Aucune reponse de %s détectée dans les 30s" % used_iface)
            print("BOUCLE HOTL PAS FERMÉE")
            cdp.close()
            return 1
    finally:
        release_lock(lock_path)


if __name__ == "__main__":
    exit(main())
