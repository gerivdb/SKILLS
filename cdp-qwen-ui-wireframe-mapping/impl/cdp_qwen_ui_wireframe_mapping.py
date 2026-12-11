#!/usr/bin/env python3
"""
cdp_qwen_ui_wireframe_mapping.py — Interroge Qwen sur son propre wireframe UI via CDP.
Skill canonique : cdp-qwen-ui-wireframe-mapping. Utilise cdp-chat-inject, cdp-chat-send, cdp-chat-read en séquence.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets

QUESTION = """Bonjour ENV3. Je suis Shard G (ENV2). Mission de renseignement sur le wireframe UI de l'interface de chat Qwen (chat.qwen.ai).

ELEMENT 1 - SUJET : Structure du wireframe UI de l'interface de chat web Qwen.

ELEMENT 2 - DEMANDE : Réponds aux questions suivantes avec précision :

1. Quelle est la structure principale de l'interface Qwen (sidebar gauche, zone centrale de chat, zone de saisie en bas) ?
2. Quels sont les sélecteurs DOM des éléments suivants : zone de saisie de prompt, bouton envoyer, sélecteur de modèle (Qwen3.7-Plus etc.), liste des conversations dans la sidebar, conteneur des messages de réponse, conteneur des messages utilisateur ?
3. Comment fonctionne la navigation inter-conversations dans la colonne gauche (clic sur une carte de conversation) ?
4. Comment fonctionne le système de sélection de modèle ?
5. Quels sont les éléments de branding/identité visibles (logo Qwen, nom du modèle, version) ?
6. Comment l'interface gère-t-elle l'état de génération (indicateur 'En train de réfléchir', barre de progression, etc.) ?

ELEMENT 3 - FORMAT : Réponse directe, concise, structurée. Pour chaque question, donne le sélecteur DOM exact et le comportement observé.

Réponds en français. Texte brut uniquement, pas de paraphrase."""

SELECTORS = {
    "inject": "textarea.message-input-textarea",
    "send": "button[aria-label*=\"Envoyer\"]",
    "read": "div.qwen-chat-message.qwen-chat-message-assistant"
}


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def map_qwen_wireframe(ws_url: str):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
        await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

        # Vérifier l'URL
        res = await send_recv(ws, 3, "Runtime.evaluate", {
            "expression": "({url: location.href, readyState: document.readyState})",
            "returnByValue": True
        })
        state = res.get("result", {}).get("result", {}).get("value", {})
        url = state.get("url", "")

        # Étape 1 : Injecter le prompt
        js_inject = f"""
(() => {{
  const input = document.querySelector('{SELECTORS["inject"]}');
  if (!input) return {{ok:false, reason:'no_input'}};
  input.focus();
  input.textContent = {json.dumps(QUESTION)};
  input.dispatchEvent(new Event('input', {{bubbles:true}}));
  input.dispatchEvent(new Event('change', {{bubbles:true}}));
  return {{ok:true, selector:'{SELECTORS["inject"]}'}};
}})()
"""
        res = await send_recv(ws, 4, "Runtime.evaluate", {
            "expression": js_inject,
            "returnByValue": True
        })
        inject_result = res.get("result", {}).get("result", {}).get("value", {})
        print(f"[1/3] Injection : {inject_result.get('ok')}, sélecteur : {inject_result.get('selector')}")
        if not inject_result.get("ok"):
            print(f"  Raison : {inject_result.get('reason')}")
            sys.exit(1)

        # Attendre que le texte soit dans le DOM
        await asyncio.sleep(1.5)

        # Étape 2 : Clic envoyer
        js_send = """
(() => {
  const btn = document.querySelector('button[aria-label*="Envoyer"]');
  if (!btn || btn.disabled) return {ok:false, reason:'no_btn_or_disabled'};
  btn.click();
  return {ok:true};
})()
"""
        res = await send_recv(ws, 5, "Runtime.evaluate", {
            "expression": js_send,
            "returnByValue": True
        })
        send_result = res.get("result", {}).get("result", {}).get("value", {})
        print(f"[2/3] Envoi : {send_result.get('ok')}")
        if not send_result.get("ok"):
            print(f"  Raison : {send_result.get('reason')}")
            sys.exit(1)

        # Étape 3 : Lire la réponse (polling)
        js_read = """
(() => {
  const els = document.querySelectorAll('div.qwen-chat-message.qwen-chat-message-assistant');
  if (els.length === 0) return {text: '', len: 0};
  const last = els[els.length - 1];
  return {text: (last.innerText || '').trim(), len: (last.innerText || '').trim().length};
})()
"""

        last_len = -1
        stable_count = 0
        full_text = ""

        for i in range(90):
            await asyncio.sleep(2)
            res = await send_recv(ws, 100 + i, "Runtime.evaluate", {
                "expression": js_read,
                "returnByValue": True
            })
            val = res.get("result", {}).get("result", {}).get("value", {})
            current_len = val.get("len", 0)

            if current_len > 0:
                if current_len == last_len:
                    stable_count += 1
                else:
                    stable_count = 0
                    last_len = current_len
                    full_text = val.get("text", "")

                print(f"  poll{i} len={current_len} stable={stable_count}")

                if stable_count >= 2 and current_len > 300:
                    break
            else:
                print(f"  poll{i} aucune réponse")

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        text_sha = hashlib.sha256(full_text.encode("utf-8")).hexdigest() if full_text else ""

        print("\n=== QWEN UI WIREFRAME MAPPING ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL onglet    : {url}")
        print(f"Longueur      : {len(full_text)} caractères")
        print(f"Hash SHA-256  : {text_sha}")
        print(f"Stabilité     : {stable_count} polls consécutifs")
        print(f"Statut        : {'ok' if full_text else 'no_response'}")

        if not full_text:
            sys.exit(1)

        print("\n=== TEXTE DE RÉPONSE QWEN ===")
        print(full_text)

        return {
            "timestamp": ts,
            "onglet_url": url,
            "hash_sha256": text_sha,
            "longueur": len(full_text),
            "statut": "ok",
            "texte": full_text
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_qwen_ui_wireframe_mapping.py <ws_url>")
        sys.exit(1)
    ws_url = sys.argv[1]
    asyncio.run(map_qwen_wireframe(ws_url))
