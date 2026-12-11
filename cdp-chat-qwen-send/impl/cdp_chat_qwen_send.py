#!/usr/bin/env python3
"""
cdp_chat_qwen_send.py — Préparation d'un message vers le chat Qwen via CDP (attach-only 9222, Profil 2).
Mode Human-in-the-Loop (ADR-HUMAN-IN-THE-LOOP-009) : le script injecte le texte dans le textarea
via le setter React et place le focus, puis exécute Page.reload() + vérification de l'historique
(Refresh & Verify, ADR-ENV2-RESILIENCE-010). L'envoi (touche Entrée physique) est laissé
à l'utilisateur, car Qwen bloque les événements synthétiques (isTrusted=false).
Patron deepseek-synaptic-gateway-cdp (L4).
Intègre ADR-CDP-QWEN-AUTOMATION-004, ADR-HUMAN-IN-THE-LOOP-009 et ADR-ENV2-RESILIENCE-010.
"""
import sys
import json
import websocket
import urllib.request
import time
from datetime import datetime, timezone

CDP_PORT = 9222
TARGET_URL = "https://chat.qwen.ai/c/0ba6da36-f169-45f6-bd96-50da367c0425"
TAB_ID = sys.argv[2] if len(sys.argv) > 2 else "8DA43337DE3E94C5CFCFDF252197497E"
MESSAGE = sys.argv[1] if len(sys.argv) > 1 else ""
CONTEXT_FILE = r"D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\2026-1127-preprompt-qwen.txt"


def cdp_send(ws, method, params, cid_counter):
    cid_counter[0] += 1
    cid = cid_counter[0]
    ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
    while True:
        raw = ws.recv()
        resp = json.loads(raw)
        if resp.get("id") == cid:
            return resp


def get_ws_url(tab_id):
    resp = urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json", timeout=10)
    tabs = json.load(resp)
    for t in tabs:
        if t.get("id") == tab_id:
            return t.get("webSocketDebuggerUrl"), t.get("url")
    raise RuntimeError(f"Onglet {tab_id} introuvable")


def js_escape(text):
    """Échappe pour insertion dans une chaîne JS délimitée par guillemets simples."""
    return text.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")


def inject_react_and_focus(ws, cid_counter, text):
    """Injection JS React forcée (setter + input + change) puis focus sur le textarea.
    Ne tente PAS d'envoyer : l'envoi est de la responsabilité de l'utilisateur (Entrée physique).
    Retourne {success: bool, length: int} ou {error: str}."""
    escaped = js_escape(text)
    expr = f"""(function(){{
        var el=document.querySelector('textarea[placeholder="Demander à Qwen"]');
        if(!el){{return {{error:"Textarea introuvable"}};}}
        var desc=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value');
        desc.set.call(el,'{escaped}');
        el.dispatchEvent(new Event('input',{{bubbles:true}}));
        el.dispatchEvent(new Event('change',{{bubbles:true}}));
        el.focus();
        return {{success:true,length:el.value.length}};
    }})()"""
    r = cdp_send(ws, "Runtime.evaluate", {"expression": expr, "returnByValue": True}, cid_counter)
    return r.get("result", {}).get("result", {}).get("value")


def check_state(ws, cid_counter, message):
    """Vérifie l'état du textarea après injection."""
    r = cdp_send(ws, "Runtime.evaluate", {
        "expression": "var t=document.querySelector('textarea[placeholder=\"Demander à Qwen\"]');t?t.value.length:-1",
        "returnByValue": True,
    }, cid_counter)
    textarea_len = r.get("result", {}).get("result", {}).get("value", -1)

    escaped_msg = js_escape(message)
    r2 = cdp_send(ws, "Runtime.evaluate", {
        "expression": "document.body.innerText.includes('" + escaped_msg + "')",
        "returnByValue": True,
    }, cid_counter)
    message_present = r2.get("result", {}).get("result", {}).get("value", False)

    return textarea_len, message_present


def refresh_and_verify(ws, cid_counter, message):
    """Refresh & Verify (ADR-ENV2-RESILIENCE-010) : Page.reload() puis vérification du DOM.
    Retourne le code retour de Page.reload() et le statut de présence du message dans l'historique."""
    # 1. Rafraîchissement de la page (F5 équivalent)
    r = cdp_send(ws, "Page.reload", {}, cid_counter)
    reload_ok = r.get("result", {}).get("result", {}).get("error") is None
    time.sleep(3.0)  # Attendre que la page se recharge et que Qwen rende l'historique

    # 2. Vérifier si le message est présent dans l'historique Qwen après reload
    escaped_msg = js_escape(message)
    r2 = cdp_send(ws, "Runtime.evaluate", {
        "expression": ("var msgs=document.querySelectorAll('div[data-role=\"message\"], article.message-item, [class*=\"message\"]');"
                       "var found=false; var text='';"
                       "for(var i=0;i<msgs.length;i++){"
                       "var t=msgs[i].innerText||'';"
                       "if(t.includes('" + escaped_msg + "')){found=true; text=t; break;}}"
                       "return {found:found, count:msgs.length, lastText: text.substring(0,200)};"),
        "returnByValue": True,
    }, cid_counter)
    hist = r2.get("result", {}).get("result", {}).get("value", {"found": False, "count": 0, "lastText": ""})

    return {
        "reload_ok": reload_ok,
        "message_in_history": hist.get("found", False),
        "history_count": hist.get("count", 0),
        "history_sample": hist.get("lastText", ""),
    }


def prepare_message(message, tab_id):
    """Prépare le message dans le textarea Qwen (injection seule, pas d'envoi).
    L'utilisateur doit appuyer sur Entrée physiquement pour envoyer."""
    start = time.perf_counter()
    ws_url, current_url = get_ws_url(tab_id)
    ws = websocket.create_connection(ws_url, timeout=30)
    cid_counter = [0]

    try:
        cdp_send(ws, "Page.enable", {}, cid_counter)
        cdp_send(ws, "Runtime.enable", {}, cid_counter)
        cdp_send(ws, "Input.enable", {}, cid_counter)
        cdp_send(ws, "DOM.enable", {}, cid_counter)

        if current_url != TARGET_URL:
            cdp_send(ws, "Page.navigate", {"url": TARGET_URL}, cid_counter)
            time.sleep(2.0)
        else:
            time.sleep(0.5)

        cdp_send(ws, "Page.bringToFront", {}, cid_counter)
        time.sleep(0.3)

        # Contexte preprompt en premier si fichier présent
        context = None
        try:
            with open(CONTEXT_FILE, "r", encoding="utf-8") as f:
                context = f.read()
        except FileNotFoundError:
            context = None
        if context:
            inject_react_and_focus(ws, cid_counter, context)
            time.sleep(0.5)

        # Insertion du message principal (injection React forcée, pas d'envoi)
        inject_result = inject_react_and_focus(ws, cid_counter, message)
        time.sleep(1.0)

        # Refresh & Verify (ADR-ENV2-RESILIENCE-010) : Page.reload() puis vérification de l'historique
        refresh_result = refresh_and_verify(ws, cid_counter, message)

        elapsed = time.perf_counter() - start
        textarea_len, message_present = check_state(ws, cid_counter, message)

        return {
            "ok": True,
            "skill": "cdp-chat-qwen-send",
            "pattern": "deepseek-synaptic-gateway-cdp",
            "mode": "human-in-the-loop",
            "tab_id": tab_id,
            "target_url": TARGET_URL,
            "textarea_selector": 'textarea[placeholder="Demander à Qwen"]',
            "insert_method": "React setter + input/change events + focus (préparation uniquement)",
            "message_length": len(message),
            "context_injected": bool(context),
            "inject_result": inject_result,
            "textarea_length_after": textarea_len,
            "message_present_in_dom": message_present,
            "refresh_and_verify": refresh_result,
            "elapsed_seconds": round(elapsed, 4),
            "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "action_requise": "APPUYEZ SUR LA TOUCHE ENTRÉE DE VOTRE CLAVIER PHYSIQUE POUR ENVOYER À QWEN, PUIS RELANCEZ LE SKILL POUR VÉRIFIER (refresh_and_verify)",
        }
    finally:
        ws.close()


def main():
    if not MESSAGE:
        print("Usage: python cdp_chat_qwen_send.py \"<message>\" [tab_id]", file=sys.stderr)
        sys.exit(2)
    result = prepare_message(MESSAGE, TAB_ID)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print()
    print("========================================================================")
    print("[SUCCÈS PARTIEL] Texte injecté dans le textarea Qwen + Page.reload() exécuté.")
    print("[ACTION REQUISE] Appuyez sur la touche ENTRÉE de votre clavier physique pour envoyer à Qwen.")
    print("[VERIFICATION] Relancez ce script après envoi manuel pour vérifier (refresh_and_verify).")
    print("========================================================================")


if __name__ == "__main__":
    main()
