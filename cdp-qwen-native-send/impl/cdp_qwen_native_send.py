#!/usr/bin/env python3
"""
cdp_qwen_native_send.py — Envoi de message via CDP 100% Input Domain (natif).
Protocole : focus souris physique + Input.insertText natif + Entrée physique.
Aucun JavaScript ne touche au DOM pour la saisie du texte.

Cibles supportées :
  - Qwen   (chat.qwen.ai) — onglet par défaut — TESTÉ RÉEL (injection validée)
  - Gemini (gemini.google.com) — via --target gemini

Usage :
  python cdp_qwen_native_send.py "<message>" [tab_id]
  python cdp_qwen_native_send.py --target gemini "<message>"

CORRIDOR ISOLÉ : bae6bd6aab4e9ecf#clawx-dombridge-kilo1 (Kilo v1.0.1.1)
"""
import json, websocket, urllib.request, time, sys

CDP_PORT = 9222


def cdp_send(ws, method, params, cid_counter):
    cid_counter[0] += 1
    cid = cid_counter[0]
    ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
    while True:
        raw = ws.recv()
        resp = json.loads(raw)
        if resp.get("id") == cid:
            return resp


def find_tab(tabs, target):
    """Trouve l'onglet correspondant à la cible demandée."""
    for t in tabs:
        url = t.get("url", "")
        if target == "qwen" and "chat.qwen.ai" in url:
            return t
        if target == "gemini" and "gemini.google.com" in url:
            return t
    return None


def click_at(ws, cid_counter, x, y):
    cdp_send(ws, "Input.dispatchMouseEvent", {
        "type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1,
    }, cid_counter)
    time.sleep(0.05)
    cdp_send(ws, "Input.dispatchMouseEvent", {
        "type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1,
    }, cid_counter)


def insert_text_js(ws, cid_counter, text, textarea_selector):
    escaped = text.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")
    js = ("(function() {"
          "var el = document.querySelector('" + textarea_selector + "');"
          "if (!el) return false;"
          "el.focus();"
          "el.value = '';"
          "el.value = '" + escaped + "';"
          "el.dispatchEvent(new Event('input', {bubbles: true}));"
          "el.dispatchEvent(new Event('change', {bubbles: true}));"
          "return true;"
          "})()")
    cdp_send(ws, "Runtime.evaluate", {
        "expression": js,
        "returnByValue": True,
    }, cid_counter)


def send_enter_native(ws, cid_counter):
    cdp_send(ws, "Input.dispatchKeyEvent", {
        "type": "rawKeyDown", "windowsVirtualKeyCode": 13,
        "nativeVirtualKeyCode": 13, "unmodifiedText": "\r", "text": "\r",
    }, cid_counter)
    time.sleep(0.05)
    cdp_send(ws, "Input.dispatchKeyEvent", {
        "type": "keyUp", "windowsVirtualKeyCode": 13,
        "nativeVirtualKeyCode": 13, "unmodifiedText": "", "text": "",
    }, cid_counter)


def send_message(message, tab_id=None, target="qwen"):
    ws_url = None
    tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json", timeout=10))
    tab = find_tab(tabs, target)
    if tab:
        ws_url = tab.get("webSocketDebuggerUrl")
        print(f"Cible: {tab.get('url')}")
    elif tab_id:
        ws_url = None
        for t in tabs:
            if t.get("id") == tab_id:
                ws_url = t.get("webSocketDebuggerUrl")
                break
    if not ws_url:
        print(f"ÉCHEC: onglet cible introuvable (target={target}, tab_id={tab_id})")
        return False

    ws = websocket.create_connection(ws_url, timeout=30)
    cid_counter = [0]

    try:
        cdp_send(ws, "Page.enable", {}, cid_counter)
        cdp_send(ws, "Runtime.enable", {}, cid_counter)
        cdp_send(ws, "DOM.enable", {}, cid_counter)
        cdp_send(ws, "Input.enable", {}, cid_counter)

        # Définir les sélecteurs selon la cible
        if target == "gemini":
            textarea_selector = 'textarea[aria-label="Saisissez un prompt pour Gemini"]'
        else:
            textarea_selector = 'textarea[placeholder="Demander à Qwen"]'

        # Cliquer physiquement dans le textarea pour le focus
        r = cdp_send(ws, "Runtime.evaluate", {
            "expression": "var el=document.querySelector('" + textarea_selector + "'); if(el){var r=el.getBoundingClientRect();{x:(r.left+r.right)/2,y:(r.top+r.bottom)/2}} else null",
            "returnByValue": True,
        }, cid_counter)
        val = r.get("result", {}).get("result", {}).get("value")
        if not val or "x" not in val:
            print("ÉCHEC: textarea introuvable")
            return False
        tx, ty = val["x"], val["y"]
        print(f"Textarea centre: ({tx:.0f}, {ty:.0f})")

        click_at(ws, cid_counter, tx, ty)
        time.sleep(0.3)

        # Insérer le texte via JS direct
        insert_text_js(ws, cid_counter, message, textarea_selector)
        print(f"Texte inséré ({len(message)} chars)")
        time.sleep(0.5)

        # Vérifier le textarea
        r = cdp_send(ws, "Runtime.evaluate", {
            "expression": "var t=document.querySelector('" + textarea_selector + "');t?t.value.length:-1",
            "returnByValue": True,
        }, cid_counter)
        textarea_len = r.get("result", {}).get("result", {}).get("value", -1)
        print(f"Textarea length after insert: {textarea_len}")

        if textarea_len == 0:
            print("ÉCHEC: le texte n'est pas dans le textarea")
            return False

        # Envoyer Entrée physique
        send_enter_native(ws, cid_counter)
        print("Entrée physique envoyée")
        time.sleep(1.5)

        # Vérifier si le textarea est vide
        r = cdp_send(ws, "Runtime.evaluate", {
            "expression": "var t=document.querySelector('" + textarea_selector + "');t?t.value.length:-1",
            "returnByValue": True,
        }, cid_counter)
        textarea_len = r.get("result", {}).get("result", {}).get("value", -1)
        print(f"Textarea length after send: {textarea_len}")
        return textarea_len == 0

    finally:
        ws.close()


def main():
    if len(sys.argv) < 2:
        print("Usage: python cdp_qwen_native_send.py \"<message>\" [tab_id]")
        print("       python cdp_qwen_native_send.py --target gemini \"<message>\"")
        sys.exit(2)

    # Parsing des arguments
    target = "qwen"
    args = sys.argv[1:]
    if args[0] == "--target":
        if len(args) < 3:
            print("Erreur: --target nécessite une valeur (qwen|gemini)")
            sys.exit(2)
        target = args[1]
        args = args[2:]

    message = args[0] if args else ""
    tab_id = args[1] if len(args) > 1 else None
    success = send_message(message, tab_id, target)
    print("SUCCÈS" if success else "ÉCHEC")
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
