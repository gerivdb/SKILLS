#!/usr/bin/env python3
"""
cdp_chat_gemini_read.py — Lecture de la réponse assistant du chat Gemini via CDP.
Lit le sélecteur CSS depuis la base de données UI cartographie (chat-playground-ui.db).
Utilise du polling avec détection de stabilité.
Usage: python cdp_chat_gemini_read.py [cdp_tab_id] [timeout_sec] [poll_interval_ms] [stability_polls]
"""

import sys
import json
import hashlib
import sqlite3
import time
import websocket
import urllib.request
from datetime import datetime, timezone

DB_PATH = r"D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db"
CDP_PORT = 9222
GEMINI_URL_PATTERN = "gemini.google.com"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def read_selector_from_db() -> dict:
    """Lit le sélecteur CSS du message assistant Gemini depuis la base SQLite."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT e.css_selector, sv.is_valid, sv.validation_method, sv.sha256_dom, sv.validated_at
        FROM ui_elements e
        JOIN ui_groups g ON e.group_id = g.id
        JOIN playgrounds p ON e.playground_id = p.id
        LEFT JOIN selectors_validation sv ON e.id = sv.element_id
        WHERE p.name = 'gemini' AND e.label = 'Message assistant'
    """)
    row = cur.fetchone()
    conn.close()
    if not row:
        raise RuntimeError("Sélecteur message assistant Gemini introuvable dans la base de données UI")
    return {
        "selector": row[0],
        "is_valid": bool(row[1]),
        "validation_method": row[2],
        "sha256_dom": row[3],
        "validated_at": row[4],
    }


def get_gemini_tab_id() -> str:
    """Trouve l'ID de l'onglet Gemini via l'API CDP."""
    resp = urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/list", timeout=10)
    tabs = json.load(resp)
    for t in tabs:
        url = t.get("url", "")
        if GEMINI_URL_PATTERN in url and t.get("type") == "page":
            return t.get("id")
    raise RuntimeError("Aucun onglet Gemini trouvé sur le port CDP")


def get_ws_url(tab_id: str) -> str:
    """Récupère l'URL WebSocket de debug pour un onglet donné."""
    resp = urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json", timeout=10)
    tabs = json.load(resp)
    for t in tabs:
        if t.get("id") == tab_id:
            return t.get("webSocketDebuggerUrl")
    raise RuntimeError(f"Onglet {tab_id} introuvable")


def cdp_send(ws, method: str, params: dict, cid_counter: list) -> dict:
    """Envoie une commande CDP et attend la réponse correspondante."""
    cid_counter[0] += 1
    cid = cid_counter[0]
    msg = {"id": cid, "method": method, "params": params or {}}
    ws.send(json.dumps(msg))
    while True:
        raw = ws.recv()
        resp = json.loads(raw)
        if resp.get("id") == cid:
            return resp


def read_assistant_response(
    selector: str,
    tab_id: str | None = None,
    timeout_sec: int = 60,
    poll_interval_ms: int = 1000,
    stability_polls: int = 2,
) -> dict:
    """Lit la réponse assistant Gemini avec détection de stabilité via CDP."""
    if tab_id is None:
        tab_id = get_gemini_tab_id()

    ws_url = get_ws_url(tab_id)
    ws = websocket.create_connection(ws_url, timeout=30)
    cid_counter = [0]

    try:
        # Enable Page and Runtime
        cdp_send(ws, "Page.enable", {}, cid_counter)
        cdp_send(ws, "Runtime.enable", {}, cid_counter)

        # Polling loop with stability detection
        start_time = time.time()
        stable_count = 0
        previous_text = ""
        last_text = ""

        while (time.time() - start_time) < timeout_sec:
            expression = (
                f"var els = document.querySelectorAll('{selector}');"
                f"if(els.length > 0) {{"
                f"  var last = els[els.length - 1];"
                f"  last.innerText.trim();"
                f"}} else 'no_elements'"
            )
            resp = cdp_send(
                ws,
                "Runtime.evaluate",
                {"expression": expression, "returnByValue": True},
                cid_counter,
            )

            result = resp.get("result", {})
            value = result.get("result", {}).get("value", "")
            exception = result.get("result", {}).get("exceptionDetails")

            if exception:
                return {
                    "ok": False,
                    "error": f"CDP evaluate exception: {exception}",
                    "cdp_tab_id": tab_id,
                }

            if "no_elements" in str(value):
                time.sleep(poll_interval_ms / 1000.0)
                continue

            current_text = str(value).strip()

            if current_text == previous_text:
                stable_count += 1
            else:
                stable_count = 0

            previous_text = current_text
            last_text = current_text

            if stable_count >= stability_polls:
                break

            time.sleep(poll_interval_ms / 1000.0)

        if stable_count < stability_polls:
            return {
                "ok": False,
                "error": f"Stabilité non atteinte après {timeout_sec}s (dernier texte: {last_text[:80]}...)",
                "cdp_tab_id": tab_id,
                "partial_response": last_text,
            }

        return {
            "ok": True,
            "skill": "cdp-chat-gemini-read",
            "playground": "gemini",
            "selector": selector,
            "response": last_text,
            "response_length": len(last_text),
            "sha256_response": sha256(last_text),
            "stability_polls": stable_count,
            "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "cdp_tab_id": tab_id,
        }
    finally:
        ws.close()


def main():
    tab_id = sys.argv[1] if len(sys.argv) > 1 else None
    timeout_sec = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    poll_interval_ms = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    stability_polls = int(sys.argv[4]) if len(sys.argv) > 4 else 2

    # Read selector from DB
    selector_info = read_selector_from_db()
    selector = selector_info["selector"]

    # Read
    result = read_assistant_response(
        selector, tab_id, timeout_sec, poll_interval_ms, stability_polls
    )

    # Add DB metadata
    result["selector_sha256"] = sha256(selector)
    result["selector_is_valid"] = selector_info["is_valid"]
    result["selector_validation_method"] = selector_info["validation_method"]
    result["selector_validated_at"] = selector_info["validated_at"]

    print(json.dumps(result, indent=2, ensure_ascii=False))

    if not result.get("ok"):
        sys.exit(1)


if __name__ == "__main__":
    main()
