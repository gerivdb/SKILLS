#!/usr/bin/env python3
"""
dax_loop_max_attempts_limiter.py — Limite le nombre d'envois sans réponse avant arrêt.
Usage : python dax_loop_max_attempts_limiter.py [max_attempts] [historique_file]
Code de retour : 0 = envoi autorisé, 1 = limite atteinte (blocage)
"""

import json
import sys
from pathlib import Path

HISTORIQUE_FILE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("dax_captures/attempt_history.jsonl")


def main():
    if len(sys.argv) < 2:
        print("Usage: python dax_loop_max_attempts_limiter.py <max_attempts> [historique_file]")
        return 1
    max_attempts = int(sys.argv[1])

    if not HISTORIQUE_FILE.exists():
        print("AUTORISÉ: aucun historique, premier envoi")
        return 0

    attempts_sans_reponse = 0
    try:
        for line in HISTORIQUE_FILE.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry.get("type") == "send":
                attempts_sans_reponse += 1
            elif entry.get("type") == "response":
                attempts_sans_reponse = 0
    except (json.JSONDecodeError, UnicodeDecodeError):
        print("AUTORISÉ: historique illisible")
        return 0

    if attempts_sans_reponse >= max_attempts:
        print(f"BLOQUÉ: {attempts_sans_reponse} envois sans réponse (limite: {max_attempts})")
        return 1

    print(f"AUTORISÉ: {attempts_sans_reponse} envois sans réponse (limite: {max_attempts})")
    return 0


if __name__ == "__main__":
    exit(main())
