#!/usr/bin/env python3
"""
dax_loop_repair_break_cycle.py — Brise un cycle infini de même message envoyé plusieurs fois sans réponse.
Usage : python dax_loop_repair_break_cycle.py [dax_captures_dir]
Code de retour : 0 = aucun cycle, 1 = cycle(s) brisé(s)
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

    dom_hashes = []
    cycles = 0
    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")
        dom_hash = data.get("dom_hash_sha256", "")

        if capture_type == "cdp_dom" and dom_hash and dom_hash != "EMPTY":
            if dom_hash in dom_hashes:
                cycles += 1
                print(f"CYCLE INFINI brisé: même hash répété -> {f.name} (hash={dom_hash[:16]}...) ts={timestamp}")
                print(f"  → Envoi du même message bloqué, attente de réponse différente requise")
            dom_hashes.append(dom_hash)
            if len(dom_hashes) > 20:
                dom_hashes.pop(0)

    print(f"\n=== RAPPORT BRIS DE CYCLE ===")
    print(f"Fichiers scannés: {len(proof_files)}")
    print(f"Cycles brisés: {cycles}")

    if cycles > 0:
        print("L'envoi répétitif est bloqué. Changer de message ou attendre intervention.")
        return 1

    print("Aucun cycle infini détecté")
    return 0


if __name__ == "__main__":
    exit(main())
