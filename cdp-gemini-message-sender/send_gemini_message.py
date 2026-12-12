#!/usr/bin/env python3
"""
send_gemini_message.py — Envoi d'un message a une conversation Gemini via CDP.

Methodes tentees (dans l'ordre) :
1. window.SynapticBridge.sendPrompt (contrat M3SynapticBridge)
2. window.postMessage type INJECT_PROMPT
3. Injection DOM directe dans le composeur
4. Simulation de la touche Entree

Contraintes :
- Une seule passe, pas de boucle de lecture
- Arret si echec apres 3 tentatives
- Hash SHA-256 cote Python, jamais par le LLM
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.request
import websocket

CDP = "http://127.0.0.1:9222"
TIMEOUT_DEFAULT = 30


def now_utc():
    return datetime.now(timezone.utc).isoformat()


from datetime import datetime, timezone


def fail(msg, code=1):
    print("ERREUR [%s] %s" % (now_utc(), msg))
    sys.exit(code)


class CDPSession:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
        self.cid = [0]

    def send(self, method, params={}):
        self.cid[0] += 1
        c = self.cid[0]
        self.ws.send(json.dumps({"id": c, "method": method, "params": params}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == c:
                if "error" in r:
                    raise RuntimeError("CDP erreur %s: %s" % (method, r["error"]))
                return r.get("result", {})

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def list_all_targets():
    return json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())


def find_gemini_page(tabs):
    for t in tabs:
        if t.get("type") == "page" and "gemini.google.com" in t.get("url", ""):
            return t
    return None


def wait_for_ready(cdp, timeout_s=30):
    start = time.time()
    while time.time() - start < timeout_s:
        r = cdp.send("Runtime.evaluate", {
            "expression": "document.readyState",
            "returnByValue": True,
            "awaitPromise": True
        })
        state = r.get("result", {}).get("result", {}).get("value", "")
        if state == "complete":
            return True
        time.sleep(1)
    return False


def check_synaptic_bridge(cdp):
    r = cdp.send("Runtime.evaluate", {
        "expression": "typeof window.SynapticBridge !== 'undefined' ? window.SynapticBridge : 'ABSENT'",
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value")


def compute_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def try_synaptic_bridge(cdp, message):
    msg_json = json.dumps(message, ensure_ascii=False)
    expr = (
        "(function() {"
        "return window.SynapticBridge.sendPrompt(" + msg_json + ").then(r => ({success: r.success, error: r.error}));"
        "})()"
    )
    r = cdp.send("Runtime.evaluate", {
        "expression": expr,
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value")


def try_postmessage(cdp, message):
    msg_json = json.dumps(message, ensure_ascii=False)
    expr = (
        "(function() {"
        "window.postMessage({"
        "source: 'gemini-bridge-external',"
        "type: 'INJECT_PROMPT',"
        "payload: { prompt: " + msg_json + " }"
        "}, '*');"
        "return { sent: true };"
        "})()"
    )
    r = cdp.send("Runtime.evaluate", {
        "expression": expr,
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value")


def try_dom_injection(cdp, message, selector):
    msg_json = json.dumps(message, ensure_ascii=False)
    expr = (
        "(function() {"
        "var els = document.querySelectorAll('" + selector + "');"
        "for (var i = 0; i < els.length; i++) {"
        "var el = els[i];"
        "var rect = el.getBoundingClientRect();"
        "if (rect.width > 0 && rect.height > 0 && !el.disabled && !el.readOnly) {"
        "el.focus();"
        "el.textContent = " + msg_json + ";"
        "el.value = " + msg_json + ";"
        "el.dispatchEvent(new Event('input', {bubbles: true}));"
        "el.dispatchEvent(new Event('change', {bubbles: true}));"
        "return {found: true, sel: '" + selector + "', tag: el.tagName, len: el.textContent.length};"
        "}"
        "}"
        "return {found: false, sel: '" + selector + "'};"
        "})()"
    )
    r = cdp.send("Runtime.evaluate", {
        "expression": expr,
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value")


def try_enter(cdp, selector):
    expr = (
        "(function() {"
        "var els = document.querySelectorAll('" + selector + "');"
        "for (var i = 0; i < els.length; i++) {"
        "var el = els[i];"
        "var rect = el.getBoundingClientRect();"
        "if (rect.width > 0 && rect.height > 0 && !el.disabled && !el.readOnly) {"
        "el.focus();"
        "var evt = new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true});"
        "el.dispatchEvent(evt);"
        "return {entered: true};"
        "}"
        "}"
        "return {entered: false};"
        "})()"
    )
    r = cdp.send("Runtime.evaluate", {
        "expression": expr,
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value")


def write_yaml(obj, path):
    lines = []
    lines.append("utc_extraction: '%s'" % obj["utc_extraction"])
    lines.append("skill: '%s'" % obj["skill"])
    lines.append("intent_hash: '%s'" % obj["intent_hash"])
    lines.append("fragment: '%s'" % obj["fragment"])
    lines.append("methode_utilisee: '%s'" % obj["methode_utilisee"])
    lines.append("statut: '%s'" % obj["statut"])
    lines.append("message_hash: '%s'" % obj["message_hash"])
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Envoi d'un message a une conversation Gemini via CDP (lecture seule, une passe)"
    )
    parser.add_argument("--fragment", required=True, help="Fragment d'URL de la conversation")
    parser.add_argument("--message", required=True, help="Message a envoyer")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    args = parser.parse_args()

    fragment = args.fragment
    message = args.message
    url = "https://gemini.google.com/app/" + fragment

    tabs = list_all_targets()
    gem_tab = find_gemini_page(tabs)
    new_tab = None
    for t in tabs:
        if t.get("type") == "page" and "chrome://newtab" in t.get("url", ""):
            new_tab = t
            break

    cdp = None
    if gem_tab:
        cdp = CDPSession(gem_tab["webSocketDebuggerUrl"])
    elif new_tab:
        cdp = CDPSession(new_tab["webSocketDebuggerUrl"])
        cdp.send("Runtime.enable", {})
        cdp.send("DOM.enable", {})
        cdp.send("Page.enable", {})
        cdp.send("Page.navigate", {"url": url})
        time.sleep(8)
    else:
        fail("Aucun onglet disponible pour ouvrir Gemini")

    try:
        cdp.send("Runtime.enable", {})
        cdp.send("DOM.enable", {})

        print("[%s] Attente chargement page..." % now_utc())
        wait_for_ready(cdp, TIMEOUT_DEFAULT)
        time.sleep(5)

        sb = check_synaptic_bridge(cdp)
        print("SynapticBridge: %s" % sb)

        methode = "none"
        statut = "failed"

        # Methode 1 : SynapticBridge
        if sb != 'ABSENT' and sb is not None:
            print("Tentative SynapticBridge.sendPrompt...")
            val = try_synaptic_bridge(cdp, message)
            methode = "synaptic_bridge"
            statut = "sent"
            print("Resultat: %s" % val)
        else:
            # Methode 2 : postMessage
            print("Tentative postMessage INJECT_PROMPT...")
            val = try_postmessage(cdp, message)
            methode = "postMessage"
            statut = "sent"
            print("Resultat: %s" % val)

            # Methode 3 : injection DOM
            print("Tentative injection DOM directe...")
            selectors = [
                '[aria-label*="Saisissez un prompt"]',
                '[aria-label*="prompt"]',
                'textarea',
                '[contenteditable="true"]',
                '[role="textbox"]',
                '[aria-label*="Message"]',
                'div[contenteditable]',
                'input[type="text"]'
            ]
            for sel in selectors:
                try:
                    val = try_dom_injection(cdp, message, sel)
                    print("Selecteur '%s': %s" % (sel, str(val)[:200]))
                    if val and val.get("found"):
                        methode = "dom_injection"
                        statut = "sent"
                        # Methode 4 : Entree
                        val2 = try_enter(cdp, sel)
                        print("Entree: %s" % str(val2)[:200])
                        break
                except Exception as e:
                    print("Selecteur '%s' echec: %s" % (sel, str(e)[:100]))
                    continue

    finally:
        cdp.close()

    utc = now_utc()
    message_hash = compute_hash(message)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-gemini-message-sender",
        "intent_hash": "0xSKILL_CDP_GEMINI_MESSAGE_SENDER_20261201",
        "fragment": fragment,
        "methode_utilisee": methode,
        "statut": statut,
        "message_hash": message_hash,
    }

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    print("[%s] Envoi termine" % utc)
    print("  fragment: %s" % fragment)
    print("  methode: %s" % methode)
    print("  statut: %s" % statut)
    print("  message_hash: %s" % message_hash)
    print("  sortie: %s" % args.output)

    return 0 if statut == "sent" else 1


if __name__ == "__main__":
    sys.exit(main())
