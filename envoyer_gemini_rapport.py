#!/usr/bin/env python3
import asyncio
import websockets
import json
from pathlib import Path

# Lire le rapport depuis un fichier (pas d'échappement en ligne de commande)
rapport_path = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\rapport_echappement_powershell.txt")
message = rapport_path.read_text(encoding="utf-8")

TARGET_ID = "ABC52FDEBAB06516AB4AA4BD6F43A90B"  # Onglet Gemini ouvert
WS_URL = f"ws://127.0.0.1:9222/devtools/page/{TARGET_ID}"

async def send_and_wait(ws, cmd_dict, timeout=10):
    cmd_id = cmd_dict["id"]
    await ws.send(json.dumps(cmd_dict))
    deadline = asyncio.get_event_loop().time() + timeout
    while True:
        remaining = deadline - asyncio.get_event_loop().time()
        if remaining <= 0:
            raise TimeoutError(f"Timeout waiting for id {cmd_id}")
        try:
            resp = json.loads(await asyncio.wait_for(ws.recv(), timeout=remaining))
        except asyncio.TimeoutError:
            raise TimeoutError(f"Timeout waiting for id {cmd_id}")
        if resp.get("id") == cmd_id:
            return resp

async def main():
    async with websockets.connect(WS_URL, open_timeout=15) as ws:
        await send_and_wait(ws, {"id": 1, "method": "Runtime.enable"})
        
        # Injecter le message dans le champ de saisie Gemini
        js_write = (
            "(function(){"
            "const el=document.querySelector('div[aria-label=\"Saisissez un prompt pour Gemini\"]');"
            "if(el){el.focus();el.textContent=" + json.dumps(message) + ";"
            "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));"
            'return "WRITE_OK";}return "WRITE_ERR";'
            "})()"
        )
        resp = await send_and_wait(ws, {"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_write, "returnByValue": True}})
        result = resp.get("result", {}).get("result", {}).get("value", "")
        print("Injection:", result)
        
        if result != "WRITE_OK":
            print("Échec de l'injection, le champ de saisie n'a pas été trouvé")
            return
        
        await asyncio.sleep(1)
        
        # Envoyer la touche Entrée
        await send_and_wait(ws, {"id": 3, "method": "Input.dispatchKeyEvent", "params": {"type": "keyDown", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13}})
        await asyncio.sleep(0.1)
        await send_and_wait(ws, {"id": 4, "method": "Input.dispatchKeyEvent", "params": {"type": "keyUp", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13}})
        
        print("Message envoyé à Gemini avec succès")

asyncio.run(main())
