#!/usr/bin/env python3
"""
dax_loop_history_analyzer.py — Analyse l'historique des boucles pour détecter les patterns cycliques récurrents.
Usage : python dax_loop_history_analyzer.py [historique_file]
Code de retour : 0 = aucun pattern récurrent, 1 = pattern(s) détecté(s)
"""

import json
import sys
from pathlib import Path

HISTORIQUE_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dax_captures/loop_history.jsonl")


def main():
    if not HISTORIQUE_FILE.exists():
        print("Aucun historique trouvé")
        return 0

    messages = []
    try:
        for line in HISTORIQUE_FILE.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry.get("type") == "send":
                messages.append(entry.get("message", ""))
    except (json.JSONDecodeError, UnicodeDecodeError):
        print("ERREUR: historique illisible")
        return 1

    # Détecter les messages répétés
    from collections import Counter
    compteur = Counter(messages)
    patterns = [(msg, count) for msg, count in compteur.items() if count > 1]

    print(f"Messages uniques: {len(compteur)}, Messages répétés: {len(patterns)}")
    for msg, count in patterns:
        print(f"  Répété {count}x: {msg[:80]}")

    if patterns:
        print("Pattern(s) cyclique(s) détecté(s)")
        return 1

    print("Aucun pattern cyclique récurrent")
    return 0


if __name__ == "__main__":
    exit(main())
