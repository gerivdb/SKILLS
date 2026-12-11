#!/usr/bin/env python3
"""
dax_cdp_timeout_handler.py — Gestion des dépassements de délai CDP sur HP Z600.
Usage : python dax_cdp_timeout_handler.py [timeout_max_secondes]
Code de retour : 0 = réponse reçue avant timeout, 1 = timeout atteint
"""

import sys
import time

DEFAULT_TIMEOUT = 30  # secondes


def main():
    timeout_max = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_TIMEOUT
    interval = 2  # vérification toutes les 2s
    elapsed = 0
    print(f"Attente réponse CDP (timeout max: {timeout_max}s, check toutes les {interval}s)")
    while elapsed < timeout_max:
        # Simulation : dans un usage réel, ici on interrogerait le DOM via CDP
        time.sleep(interval)
        elapsed += interval
        print(f"  ... {elapsed}s écoulées")
    print(f"TIMEOUT: {timeout_max}s atteintes sans réponse")
    print("Levée d'erreur explicite — pas de fausse clôture")
    return 1


if __name__ == "__main__":
    exit(main())
