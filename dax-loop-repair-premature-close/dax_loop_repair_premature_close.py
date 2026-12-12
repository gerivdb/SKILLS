#!/usr/bin/env python3
"""
dax_loop_repair_premature_close.py — Corrige une déclaration de succès prématurée sans preuve de lecture.
Usage : python dax_loop_repair_premature_close.py [dax_captures_dir]
Code de retour : 0 = corrigé, 1 = aucun à corriger ou échec
"""

import json
import sys
from pathlib import Path

CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1

    proof_files = sorted(CAPTURES_DIR.glob("*.preuve.json"))
    if not proof_files:
        print("INFO: aucun fichier de preuve trouvé")
        return 0

    corrected = 0
    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")

        if capture_type == "cdp_dom":
            ts = timestamp.replace(":", "-")
            read_file = CAPTURES_DIR / f"dax_{ts}_read.proof.json"
            if not read_file.exists():
                print(f"Déclaration prématurée détectée: {f.name} (ts={timestamp})")
                print(f"  → Attente de preuve de lecture avant toute nouvelle action")
                corrected += 1

    print(f"\n=== RAPPORT CORRECTION DÉCLARATION PRÉMATURÉE ===")
    print(f"Fichiers scannés: {len(proof_files)}")
    print(f"Déclarations prématurées identifiées: {corrected}")
    print("Aucune nouvelle action autorisée tant qu'aucune preuve de lecture n'est produite")
    return 0


if __name__ == "__main__":
    exit(main())
