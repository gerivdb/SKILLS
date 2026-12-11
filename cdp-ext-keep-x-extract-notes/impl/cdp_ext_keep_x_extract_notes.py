#!/usr/bin/env python3
"""
cdp_ext_keep_x_extract_notes.py — Extrait les notes Google Keep via KEEP-X Bridge.
Skill canonique : cdp-ext-keep-x-extract-notes. Interface content script Keep.
"""
import asyncio
import json
import sys
import hashlib
from datetime import datetime, timezone
import websockets


async def send_recv(ws, msg_id: int, method: str, params=None):
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        m = json.loads(await ws.recv())
        if m.get("id") == msg_id:
            return m


async def extract_notes(ws_url: str):
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
        await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

        res = await send_recv(ws, 3, "Runtime.evaluate", {
            "expression": "({url: location.href, readyState: document.readyState})",
            "returnByValue": True
        })
        state = res.get("result", {}).get("result", {}).get("value", {})
        url = state.get("url", "")

        js_extract = """
(() => {
  const notes = [];
  const noteEls = document.querySelectorAll('[class*="note"], [class*="Note"], .note-content, .note-item');
  for (const el of noteEls) {
    const t = (el.innerText || '').trim();
    if (t.length > 0) {
      notes.push({ text: t, len: t.length });
    }
  }
  return { notes, count: notes.length };
})()
"""
        res = await send_recv(ws, 4, "Runtime.evaluate", {
            "expression": js_extract,
            "returnByValue": True
        })
        result = res.get("result", {}).get("result", {}).get("value", {})

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        notes_text = JSON.stringify(result.get("notes", []))
        notes_sha = hashlib.sha256(notes_text.encode("utf-8")).hexdigest() if notes_text else ""

        print("=== KEEP-X - EXTRACT NOTES ===")
        print(f"Timestamp UTC : {ts}")
        print(f"URL onglet    : {url}")
        print(f"Statut        : {result.get('ok', true)}")
        print(f"Nombre notes  : {result.get('count', 0)}")
        print(f"Hash SHA-256  : {notes_sha}")
        print(f"Longueur      : {len(notes_text)} caractères")

        print("=== EXTRACTION TERMINÉE ===")
        return {
            "timestamp": ts,
            "onglet_url": url,
            "hash_sha256": notes_sha,
            "longueur": len(notes_text),
            "statut": "ok",
            "notes_count": result.get("count", 0)
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cdp_ext_keep_x_extract_notes.py <ws_url>")
        sys.exit(1)
    ws_url = sys.argv[1]
    asyncio.run(extract_notes(ws_url))
