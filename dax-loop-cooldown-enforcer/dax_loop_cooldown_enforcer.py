#!/usr/bin/env python3
"""
dax_loop_cooldown_enforcer.py — Impose une pause entre deux envois échoués.
Usage : python dax_loop_cooldown_enforcer.py [dernier_envoi_timestamp] [cooldown_secondes]
Code de retour : 0 = pause respectée, 1 = pause non respectée (trop tôt)
"""

import sys
import time
from datetime import datetime, timezone


def main():
    if len(sys.argv) < 2:
        print("Usage: python dax_loop_cooldown_enforcer.py <dernier_envoi_timestamp> [cooldown_secondes]")
        return 1
    dernier_envoi = sys.argv[1]
    cooldown = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    try:
        dt = datetime.fromisoformat(dernier_envoi.replace("Z", "+00:00"))
    except ValueError:
        print("AUTORISÉ: timestamp invalide, premier envoi")
        return 0

    maintenant = datetime.now(timezone.utc)
    ecoule = (maintenant - dt).total_seconds()

    if ecoule < cooldown:
        print(f"BLOQUÉ: pause non respectée ({ecoule:.0f}s < {cooldown}s)")
        return 1

    print(f"AUTORISÉ: pause respectée ({ecoule:.0f}s >= {cooldown}s)")
    return 0


if __name__ == "__main__":
    exit(main())
