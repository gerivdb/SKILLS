#!/usr/bin/env python3
"""
dax_loop_repair_alert.py — Alerte quand une réparation de boucle est impossible.
Usage : python dax_loop_repair_alert.py [dax_captures_dir]
Code de retour : 0 = aucune alerte, 1 = alerte(s) émise(s)
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1

    proof_files = sorted(CAPTURES_DIR.glob("*.preuve.json"))
    if not proof_files:
        print("INFO: aucun fichier de preuve trouvé")
        return 0

    alerts = 0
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
                alerts += 1
                print(f"ALERTE: réparation impossible -> {f.name} (ts={timestamp})")
                print(f"  Cause: pas de réponse DOM lue pour cet envoi")
                print(f"  Recommandation: changer de message ou attendre intervention")

    print(f"\n=== RAPPORT D'ALERTE DE RÉPARATION ===")
    print(f"Fichiers scannés: {len(proof_files)}")
    print(f"Alertes émises: {alerts}")

    if alerts > 0:
        print("Alerte: réparation(s) impossible(s) — intervention requise")
        return 1

    print("Aucune alerte de réparation")
    return 0


if __name__ == "__main__":
    exit(main())
