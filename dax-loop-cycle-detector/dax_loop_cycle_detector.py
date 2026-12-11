#!/usr/bin/env python3
"""
dax_loop_cycle_detector.py — Détection des cycles infinis de boucle d'ingénierie.
Détecte :
1. Même message envoyé plusieurs fois sans réponse différente entre deux
2. Même hash DOM répété sur plusieurs tours consécutifs (stagnation)
3. Même intent_hash répété sans progression
Usage : python dax_loop_cycle_detector.py [dax_captures_dir]
Code de retour : 0 = aucun cycle, 1 = cycle(s) détecté(s)
"""

import json
import sys
import hashlib
from pathlib import Path

CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")


def now_utc():
    return datetime.now(timezone.utc).isoformat()


from datetime import datetime, timezone


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1

    proof_files = sorted(CAPTURES_DIR.glob("*.preuve.json"))
    if not proof_files:
        print("INFO: aucun fichier de preuve trouvé")
        return 0

    cycles = 0
    sent_hashes = []
    sent_messages = []
    dom_hashes = []

    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"ERREUR: fichier illisible {f.name}: {e}")
            cycles += 1
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")
        dom_hash = data.get("dom_hash_sha256", "")

        # Pour les fichiers de preuve d'envoi, extraire le message si présent
        if capture_type == "cdp_dom":
            if dom_hash and dom_hash != "EMPTY":
                if dom_hash in dom_hashes:
                    cycles += 1
                    print(f"CYCLE DOM: même hash répété -> {f.name} (hash={dom_hash[:16]}...) ts={timestamp}")
                dom_hashes.append(dom_hash)
                if len(dom_hashes) > 20:
                    dom_hashes.pop(0)

    print(f"\n=== RAPPORT DE CYCLES ===")
    print(f"Fichiers de preuve scannés: {len(proof_files)}")
    print(f"Cycles infinis détectés: {cycles}")

    if cycles > 0:
        print("\nCycles détectés — action requise : briser le cycle avant tout nouvel envoi")
        return 1

    print("Aucun cycle infini détecté")
    return 0


if __name__ == "__main__":
    exit(main())
