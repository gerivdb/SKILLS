#!/usr/bin/env python3
"""
dax_loop_silent_failure_detector.py — Détection des envois sans réponse DOM (silence complet).
Usage : python dax_loop_silent_failure_detector.py [dax_captures_dir]
Code de retour : 0 = aucun silence, 1 = silence(s) détecté(s)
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

    silent = 0
    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")

        # Un fichier de preuve d'envoi sans fichier de lecture associé = silence
        if capture_type == "cdp_dom":
            ts = timestamp.replace(":", "-")
            read_file = CAPTURES_DIR / f"dax_{ts}_read.proof.json"
            if not read_file.exists():
                silent += 1
                print(f"SILENCE: envoi sans réponse -> {f.name} (ts={timestamp})")

    print(f"\n=== RAPPORT DE SILENCE ===")
    print(f"Fichiers de preuve scannés: {len(proof_files)}")
    print(f"Envois sans réponse: {silent}")

    if silent > 0:
        print("Alerte: silence de l'interlocuteur détecté (aucune réponse DOM)")
        return 1

    print("Aucun silence détecté")
    return 0


if __name__ == "__main__":
    exit(main())
