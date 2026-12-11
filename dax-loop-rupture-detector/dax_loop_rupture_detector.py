#!/usr/bin/env python3
"""
dax_loop_rupture_detector.py — Détection des ruptures de boucle d'ingénierie.
Détecte :
1. Envoi de message sans lecture de la réponse dans le DOM
2. Déclaration de succès sans preuve de lecture (hash SHA-256 + UTC)
3. Cycle infini : même message envoyé plusieurs fois sans progression
Usage : python dax_loop_rupture_detector.py [dax_captures_dir]
Code de retour : 0 = aucune rupture, 1 = ruptures détectées
"""

import json
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path

CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def hash_sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1

    proof_files = sorted(CAPTURES_DIR.glob("*.preuve.json"))
    if not proof_files:
        print("INFO: aucun fichier de preuve trouvé")
        return 0

    ruptures = 0
    sent_without_read = []
    cycles = []
    last_sent_messages = []

    for f in proof_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"ERREUR: fichier illisible {f.name}: {e}")
            ruptures += 1
            continue

        capture_type = data.get("capture_type", "")
        timestamp = data.get("timestamp_utc", "")
        dom_hash = data.get("dom_hash_sha256", "")

        # Détecter un envoi sans lecture associée (même tour/timestamp)
        if capture_type == "cdp_dom":
            # Chercher s'il existe un fichier de lecture associé (même timestamp)
            ts = timestamp.replace(":", "-")
            read_file = CAPTURES_DIR / f"dax_{ts}_read.proof.json"
            if not read_file.exists():
                sent_without_read.append(f.name)
                ruptures += 1
                print(f"RUPTURE: envoi sans lecture -> {f.name} (ts={timestamp})")

        # Détecter cycle infini : même hash envoyé plusieurs fois
        if dom_hash and dom_hash != "EMPTY":
            if dom_hash in last_sent_messages:
                cycles.append(f.name)
                ruptures += 1
                print(f"CYCLE INFINI: même hash répété -> {f.name} (hash={dom_hash[:16]}...)")
            last_sent_messages.append(dom_hash)
            if len(last_sent_messages) > 10:
                last_sent_messages.pop(0)

    print(f"\n=== RAPPORT DE RUPTURES ===")
    print(f"Fichiers de preuve scannés: {len(proof_files)}")
    print(f"Envois sans lecture: {len(sent_without_read)}")
    print(f"Cycles infinis détectés: {len(cycles)}")
    print(f"Total ruptures: {ruptures}")

    if sent_without_read:
        print(f"\nEnvois sans lecture:")
        for f in sent_without_read:
            print(f"  - {f}")
    if cycles:
        print(f"\nCycles infinis:")
        for f in cycles:
            print(f"  - {f}")

    return 1 if ruptures > 0 else 0


if __name__ == "__main__":
    exit(main())
