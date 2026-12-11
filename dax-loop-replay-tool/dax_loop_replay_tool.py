#!/usr/bin/env python3
"""
dax_loop_replay_tool.py — Rejoue un tour spécifique de boucle pour le debug.
Usage : python dax_loop_replay_tool.py <message> [tour_index]
Code de retour : 0 = rejet OK, 1 = échec
"""

import sys


def main():
    if len(sys.argv) < 2:
        print("Usage: python dax_loop_replay_tool.py <message> [tour_index]")
        return 1
    message = sys.argv[1]
    tour_index = sys.argv[2] if len(sys.argv) > 2 else "1"
    print(f"Rejet du tour {tour_index} avec le message: {message[:80]}")
    print("Rejet simulé - à implémenter avec CDP réel")
    return 0


if __name__ == "__main__":
    exit(main())
