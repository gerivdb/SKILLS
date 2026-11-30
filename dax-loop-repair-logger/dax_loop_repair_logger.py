#!/usr/bin/env python3
"""
dax_loop_repair_logger.py — Journalise chaque réparation de boucle avec UTC et SHA-256.
Usage : python dax_loop_repair_logger.py [dax_captures_dir]
Code de retour : 0 = journalisation OK, 1 = erreur
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

CAPTURES_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/dax_captures")
LOG_FILE = CAPTURES_DIR / "repair_log.jsonl"


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def hash_sha256(text):
    return hash_sha256(text.encode("utf-8")) if hasattr(text, 'encode') else hash_sha256(str(text).encode("utf-8"))


def main():
    if not CAPTURES_DIR.exists():
        print(f"ERREUR: répertoire introuvable : {CAPTURES_DIR}")
        return 1

    read_files = sorted(CAPTURES_DIR.glob("*_read.proof.json"))
    if not read_files:
        print("INFO: aucun fichier de preuve de lecture trouvé")
        return 0

    entries = []
    for f in read_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        entries.append({
            "source_proof": data.get("source_proof", ""),
            "response_text": data.get("response_text", "")[:200],
            "dom_hash_sha256": data.get("dom_hash_sha256", ""),
            "timestamp_utc": data.get("timestamp_utc", ""),
            "repair_timestamp_utc": data.get("repair_timestamp_utc", ""),
            "repaired": data.get("repaired", False)
        })

    log_entries = []
    for e in entries:
        log_line = json.dumps({
            "event": "repair",
            "source_proof": e["source_proof"],
            "response_text": e["response_text"],
            "dom_hash_sha256": e["dom_hash_sha256"],
            "timestamp_utc": e["timestamp_utc"],
            "repair_timestamp_utc": e["repair_timestamp_utc"],
            "repaired": e["repaired"]
        }, ensure_ascii=False)
        log_entries.append(log_line)

    LOG_FILE.write_text("\n".join(log_entries) + "\n", encoding="utf-8")
    print(f"Journal de réparation écrit: {LOG_FILE.name}")
    print(f"Entrées: {len(log_entries)}")
    return 0


if __name__ == "__main__":
    exit(main())
