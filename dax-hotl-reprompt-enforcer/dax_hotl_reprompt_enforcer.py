#!/usr/bin/env python3
"""
dax_hotl_reprompt_enforcer.py — Maintient la relance sans HITL.
Vérifie qu'une preuve de lecture existe avant toute nouvelle action.
Usage : python dax_hotl_reprompt_enforcer.py
Code de retour : 0 = preuve présente, 1 = preuve manquante (bloquer)
"""

import sys
from pathlib import Path

CAPTURES_DIR = Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")


def main():
    # Vérifier qu'il existe au moins un fichier de preuve de capture
    if not CAPTURES_DIR.exists():
        print("ALERTE: aucun répertoire dax_captures — aucune preuve de lecture")
        print("BLOQUÉ: interdiction de déclarer succès sans preuve de lecture DOM")
        return 1
    proof_files = list(CAPTURES_DIR.glob("*.preuve.json"))
    if not proof_files:
        print("ALERTE: aucun fichier de preuve (*.preuve.json) dans dax_captures/")
        print("BLOQUÉ: interdiction de déclarer succès sans preuve de lecture DOM")
        return 1
    # Prendre la preuve la plus récente
    latest = max(proof_files, key=lambda p: p.stat().st_mtime)
    print(f"Preuve de lecture trouvée: {latest.name}")
    print("Rappel: répondre, vérifier la réponse, relancer entre les exécutions")
    print("Relance automatique du tour suivant autorisée (sans HITL)")
    return 0


if __name__ == "__main__":
    exit(main())
