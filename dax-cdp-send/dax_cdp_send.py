#!/usr/bin/env python3
"""
dax_cdp_send.py — Envoi de message via CDP à une conversation chat (Gemini, DeepSeek, Qwen...).
Transport CDP générique sur 127.0.0.1:9222. Sélecteur DOM spécifique par interface.
Dry run causal + fallback interface + verrou concurrent par onglet + mode batch + CDP Router (listage onglets).
Usage : python dax_cdp_send.py "<message>" [--interface gemini] [--target <fragment>] [--no-fallback]
        python dax_cdp_send.py --batch "<msg1>" "<msg2>" ... [--interface gemini] [--target <fragment>]
        python dax_cdp_send.py --tabs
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


def list_tabs():
    """Liste tous les onglets CDP disponibles (etape 1 CDP Router)."""
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    return tabs


def acquire_lock(target_fragment):
    os.makedirs(LOCK_DIR, exist_ok=True)
    lock_path = os.path.join(LOCK_DIR, "%s.lock" % hashlib.md5(target_fragment.encode()).hexdigest())
    if os.path.exists(lock_path):
        return None
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, now_utc().encode())
        os.close(fd)
        return lock_path
    except OSError:
        return None


def release_lock(lock_path):
    try:
        os.remove(lock_path)
    except OSError:
        pass


def dry_run_causal(cdp, input_selector):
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


def frame_message(message):
    """Enveloppe le message dans le cadre fixe 4 points HITL."""
    return (
        "1. CONTEXTE: KiloCode/ENV2 (HP Z600, CDP 127.0.0.1:9222, Profil 2)\n"
        "2. ACTION: envoi message HITL via CDP pour lecture DOM et verification\n"
        "3. PREUVE: hash SHA-256 + horodatage UTC de la reponse attendue\n"
        "4. MESSAGE: %s"
    ) % message


def wait_for_reply(cdp, timeout=30):
    last_texts = set(get_texts(cdp))
    t_reply = None
    reply_text = None
    deadline = time.time() + timeout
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
    return t_reply, reply_text


def send_single(cdp, input_selector, framed_message):
    before = get_field(cdp, input_selector)
    injected = inject_message(cdp, framed_message, input_selector)
    simulate_enter(cdp, input_selector)
    t_sent = time.perf_counter()
    print("[%s] Entree simulee - message envoye (length=%d)" % (now_utc(), len(injected)))
    t_reply, reply_text = wait_for_reply(cdp)
    t_total = time.perf_counter() - t_sent
    if t_reply:
        h = hashlib.sha256(reply_text.encode("utf-8")).hexdigest()
        print("[%s] Reponse recue en %d ms | Hash SHA-256: %s | Horodatage UTC: %s" % (now_utc(), round((t_reply - t_sent) * 1000), h, now_utc()))
        return True, reply_text, h
    else:
        print("[%s] Aucune reponse detectee dans les %d s" % (now_utc(), timeout))
        return False, None, None


def send_with_fallback(tab, message, no_fallback=False, requested_interface=None):
    interfaces_to_try = FALLBACK_CHAIN[:]
    if requested_interface and requested_interface in FALLBACK_CHAIN:
        interfaces_to_try = [requested_interface] + [i for i in FALLBACK_CHAIN if i != requested_interface]

    for iface in interfaces_to_try:
        input_selector = INTERFACES[iface]["input_selector"]
        cdp = CDPSession(tab["webSocketDebuggerUrl"])
        try:
            if not dry_run_causal(cdp, input_selector):
                print("[%s] DRY RUN CAUSAL ECHEC pour interface %s" % (now_utc(), iface))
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
    parser.add_argument("message", nargs="*", help="Message(s) à envoyer. Utilisez --batch pour plusieurs.")
    parser.add_argument(
        "--batch",
        action="store_true",
        default=False,
        help="Mode batch: envoyer tous les messages fournis avec une seule session CDP",
    )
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
        help="Désactiver le fallback automatique sur d'autres interfaces",
    )
    parser.add_argument(
        "--tabs",
        action="store_true",
        default=False,
        help="Liste tous les onglets CDP disponibles (etape 1 CDP Router) et quitte",
    )
    args = parser.parse_args()

    if args.tabs:
        tabs = list_tabs()
        print("[%s] Onglets CDP disponibles sur %s :" % (now_utc(), CDP))
        for t in tabs:
            print("  id=%s | type=%s | title=%s" % (t.get("id"), t.get("type"), t.get("title", "")[:60]))
            print("    url=%s" % t.get("url", "")[:120])
            print("    ws=%s" % t.get("webSocketDebuggerUrl", ""))
        return 0

    if not args.message:
        print('Usage: python dax_cdp_send.py "<message>" [--interface <gemini|deepseek|qwen|generic>] [--target <fragment>] [--no-fallback]')
        print('       python dax_cdp_send.py --batch "<msg1>" "<msg2>" ... [--interface <...>] [--target <...>]')
        return 1

    interface = args.interface
    input_selector = INTERFACES[interface]["input_selector"]
    messages = args.message

    # Verrou concurrent par onglet
    lock_path = acquire_lock(args.target)
    if lock_path is None:
        print("[%s] ERREUR: verrou concurrent deja acquis pour l'onglet %s" % (now_utc(), args.target))
        return 1

    try:
        tab = find_target_tab(args.target)
        if not tab:
            print("ERREUR: onglet cible introuvable")
            return 1
        print("[%s] Onglet trouve: %s" % (now_utc(), args.target))

        # Envoi avec fallback
        used_iface, cdp = send_with_fallback(tab, None, no_fallback=args.no_fallback, requested_interface=interface)
        if cdp is None:
            print("[%s] ERREUR: toutes les interfaces ont echoue au dry run causal" % now_utc())
            return 1

        input_selector = INTERFACES[used_iface]["input_selector"]
        print("[%s] Interface utilisee: %s (session CDP ouverte pour batch=%s)" % (now_utc(), used_iface, args.batch))

        t0 = time.perf_counter()
        results = []

        for idx, msg in enumerate(messages, 1):
            framed = frame_message(msg)
            print("\n--- Message %d/%d ---" % (idx, len(messages)))
            success, reply_text, h = send_single(cdp, input_selector, framed)
            results.append({
                "index": idx,
                "message": msg,
                "success": success,
                "reply": reply_text,
                "hash": h,
                "utc": now_utc(),
            })

        cdp.close()
        t_total = time.perf_counter() - t0

        # Rapport final
        print("\n===== RAPPORT BATCH =====")
        print("Interface: %s | Total messages: %d | Reussis: %d | Echecs: %d" % (
            used_iface, len(messages),
            sum(1 for r in results if r["success"]),
            sum(1 for r in results if not r["success"]),
        ))
        print("Temps total: %d ms" % round(t_total * 1000))
        for r in results:
            statut = "OK" if r["success"] else "ECHEC"
            print("  [%d] %s | hash=%s | utc=%s" % (r["index"], statut, r["hash"], r["utc"]))
            if r["reply"]:
                print("      Reponse: %s" % r["reply"][:300])

        if all(r["success"] for r in results):
            print("BOUCLE HOTL FERMEE : batch %d messages envoyes et lus" % len(messages))
            return 0
        else:
            print("BOUCLE HOTL PARTIELLE : certains messages ont echoue")
            return 1
    finally:
        release_lock(lock_path)


if __name__ == "__main__":
    exit(main())
