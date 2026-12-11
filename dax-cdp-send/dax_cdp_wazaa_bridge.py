#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dax_cdp_wazaa_bridge.py — Pont CDP universel vers le bus WAZAA (port 8200 conditionnel).
Permet d'envoyer des messages CDP vers une conversation cible ET de relayer
ces messages vers le bus WAZAA pour intégration dans l'écosystème ENV3.

Usage:
  python dax_cdp_wazaa_bridge.py "<message>" [--interface gemini] [--target <fragment>]
  python dax_cdp_wazaa_bridge.py --wazaa-send "<message>" [--wazaa-port 8200]
  python dax_cdp_wazaa_bridge.py --wazaa-health [--wazaa-port 8200]

Preuves materielles requises a chaque execution:
  - code retour 0
  - hash SHA-256 (UTF-8)
  - horodatage UTC (ISO-8601)
"""

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
import urllib.error
import websocket
from datetime import datetime, timezone
from pathlib import Path

CDP = "http://127.0.0.1:9222"
DEFAULT_TARGET = "dc74e7b18d0c7f05"
WAZAA_PORT = 8200
WAZAA_HOST = "127.0.0.1"


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def find_target_tab(target_fragment=DEFAULT_TARGET):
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
    js = template.replace("%SEL%", selector_json).replace("%MSG%", msg_json)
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
        "expression": template.replace("%SEL%", selector_json),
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


def wazaa_health(port=WAZAA_PORT):
    """Vérifie que le bus WAZAA répond sur le port donné."""
    url = "http://%s:%d/health" % (WAZAA_HOST, port)
    try:
        r = urllib.request.urlopen(url, timeout=5)
        return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e), "reachable": False}


def wazaa_send(message, port=WAZAA_PORT):
    """Envoie un message au bus WAZAA via HTTP POST."""
    url = "http://%s:%d/write" % (WAZAA_HOST, port)
    data = json.dumps({"message": message, "timestamp_utc": now_utc()}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=10)
        return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e), "sent": False}


def wazaa_relay_cdp_message(reply_text, reply_hash, reply_utc, tab_target, port=WAZAA_PORT):
    """Relaye un message CDP vers le bus WAZAA."""
    payload = {
        "source": "dax_cdp_send",
        "target_tab": tab_target,
        "reply_text": reply_text,
        "reply_hash_sha256": reply_hash,
        "reply_utc": reply_utc,
        "relay_utc": now_utc(),
        "type": "cdp_message_relay",
    }
    return wazaa_send(json.dumps(payload, ensure_ascii=False), port)


def main():
    parser = argparse.ArgumentParser(description="Pont CDP universel vers WAZAA")
    parser.add_argument("message", nargs="?", help="Message a envoyer via CDP")
    parser.add_argument("--interface", "-i", choices=["gemini", "deepseek", "qwen", "generic"], default="gemini")
    parser.add_argument("--target", "-t", default=DEFAULT_TARGET)
    parser.add_argument("--allowed-target", default=None)
    parser.add_argument("--no-fallback", action="store_true", default=False)
    parser.add_argument("--wazaa-send", help="Envoyer un message au bus WAZAA")
    parser.add_argument("--wazaa-port", type=int, default=WAZAA_PORT)
    parser.add_argument("--wazaa-health", action="store_true", default=False, help="Verifier la sante du bus WAZAA")
    parser.add_argument("--wazaa-relay", action="store_true", default=False, help="Relayer le dernier message CDP vers WAZAA")
    args = parser.parse_args()

    # --- WAZAA health check ---
    if args.wazaa_health:
        result = wazaa_health(args.wazaa_port)
        print("[WAZAA] Health sur port %d:" % args.wazaa_port)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("reachable", False) else 1

    # --- WAZAA send direct ---
    if args.wazaa_send:
        result = wazaa_send(args.wazaa_send, args.wazaa_port)
        print("[WAZAA] Envoi sur port %d:" % args.wazaa_port)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if not result.get("error") else 1

    # --- CDP send ---
    if not args.message:
        print("Usage: python dax_cdp_wazaa_bridge.py \"<message>\" [--interface <...>] [--target <fragment>]")
        print("       python dax_cdp_wazaa_bridge.py --wazaa-send \"<message>\" [--wazaa-port <port>]")
        print("       python dax_cdp_wazaa_bridge.py --wazaa-health [--wazaa-port <port>]")
        return 1

    if args.allowed_target and args.target != args.allowed_target:
        print("[ERREUR] cible %s non autorisee. Cible attendue: %s" % (args.target, args.allowed_target))
        return 1

    tab = find_target_tab(args.target)
    if not tab:
        print("[ERREUR] onglet cible introuvable: %s" % args.target)
        return 1

    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    cdp.send("Runtime.enable", {})
    cdp.send("DOM.enable", {})

    input_selector = '[aria-label="Saisissez un prompt pour Gemini"]'
    before = inject_message(cdp, "", input_selector)
    injected = inject_message(cdp, args.message, input_selector)
    simulate_enter(cdp, input_selector)

    t_reply, reply_text = wait_for_reply(cdp)
    cdp.close()

    if not reply_text:
        print("[ERREUR] Aucune reponse de Gemini detectee")
        return 1

    h = sha256_text(reply_text)
    utc = now_utc()

    print("[REPONSE] %s" % reply_text[:200])
    print("[HASH SHA-256] %s" % h)
    print("[HORODATAGE UTC] %s" % utc)
    print("[CODE RETOUR] 0")
    print("[BOUCLE HOTL] Fermée : envoi + lecture de la reponse")

    # --- WAZAA relay ---
    if args.wazaa_relay:
        relay_result = wazaa_relay_cdp_message(reply_text, h, utc, args.target, args.wazaa_port)
        print("[WAZAA RELAY] %s" % json.dumps(relay_result, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    sys.exit(main())
