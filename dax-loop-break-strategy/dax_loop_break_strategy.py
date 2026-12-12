#!/usr/bin/env python3
"""
dax_loop_break_strategy.py — Définit la stratégie de bris de cycle selon le type d'erreur.
Usage : python dax_loop_break_strategy.py <type_erreur>
Code de retour : 0 = stratégie définie, 1 = type inconnu
"""

import sys


def main():
    if len(sys.argv) < 2:
        print("Usage: python dax_loop_break_strategy.py <type_erreur>")
        print("Types: rupture, cycle, silence, prematuree")
        return 1

    type_erreur = sys.argv[1].lower()

    stratégies = {
        "rupture": "Relire la réponse dans le DOM, écrire une preuve de lecture (hash SHA-256 + UTC)",
        "cycle": "Changer de message ou attendre intervention, bloquer l'envoi répétitif",
        "silence": "Attendre une réponse ou changer de canal, ne pas déclarer succès",
        "prematuree": "Bloquer toute clôture, exiger une preuve de lecture avant toute nouvelle action",
    }

    if type_erreur not in stratégies:
        print(f"ERREUR: type inconnu '{type_erreur}'. Types valides: {', '.join(stratégies.keys())}")
        return 1

    print(f"Stratégie pour '{type_erreur}': {stratégies[type_erreur]}")
    return 0


if __name__ == "__main__":
    exit(main())
