#!/usr/bin/env python3
"""
cdp_gemini_discover.py — Découverte de cible CDP gemini.google.com sur le port 9222.
Mode attach-only. Retourne l'ID et l'URL WebSocket de la cible.
Conforme à la règle Absolute Portability : ressources adjacentes via Path(__file__).parent.
"""
import json
import sys
import urllib.request


def discover_gemini_target():
    """Récupère la target CDP dont l'URL contient gemini.google.com sur le port 9222."""
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=5) as resp:
        targets = json.loads(resp.read().decode("utf-8"))
    for t in targets:
        if "gemini.google.com" in t.get("url", ""):
            print(f"[OK] Cible Gemini : {t['id']} | {t.get('url')}")
            print(f"[WS_URL] {t['webSocketDebuggerUrl']}")
            return t
    print("[ERREUR] Aucune cible Gemini joignable sur 127.0.0.1:9222.")
    sys.exit(1)


if __name__ == "__main__":
    discover_gemini_target()
