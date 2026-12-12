#!/usr/bin/env python3
"""
dax_loop_cleanup.py — Nettoie les fichiers de preuve de test validés.
Usage : python dax_loop_cleanup.py [dax_captures_dir]
Code de retour : 0 = nettoyage OK, 1 = erreur
"""

import sys
from pathlib import Path

CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dax_captures")


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1
    # Nettoyage des fichiers temporaires (à implémenter selon la politique de rétention)
    print(f"Nettoyage de {CAPTURES_DIR} - à implémenter selon politique de rétention")
    return 0


if __name__ == "__main__":
    exit(main())
