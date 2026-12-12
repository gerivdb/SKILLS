#!/usr/bin/env python3
"""
dax_loop_premature_close_detector.py — Détection des déclarations de succès sans preuve de lecture.
Usage : python dax_loop_premature_close_detector.py [dax_captures_dir]
Code de retour : 0 = aucune déclaration prématurée, 1 = déclaration(s) prématurée(s) détectée(s)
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

    premature = 0
    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")

        # Un fichier de preuve d'envoi sans fichier de lecture associé = déclaration potentielle prématurée
        if capture_type == "cdp_dom":
            ts = timestamp.replace(":", "-")
            read_file = CAPTURES_DIR / f"dax_{ts}_read.proof.json"
            if not read_file.exists():
                premature += 1
                print(f"PRÉMATURÉ: déclaration sans preuve de lecture -> {f.name} (ts={timestamp})")

    print(f"\n=== RAPPORT DÉCLARATIONS PRÉMATURÉES ===")
    print(f"Fichiers de preuve scannés: {len(proof_files)}")
    print(f"Déclarations prématurées: {premature}")

    if premature > 0:
        print("Alerte: déclaration(s) de succès sans preuve de lecture détectée(s)")
        return 1

    print("Aucune déclaration prématurée détectée")
    return 0


if __name__ == "__main__":
    exit(main())
