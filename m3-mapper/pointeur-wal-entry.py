#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-wal-entry.py — Écriture d'entrée WAL pour les pointeurs.

Génère une entrée WAL (Write-Ahead Log) pour chaque création ou modification
d'un pointeur, assurant la traçabilité et la cohérence causale dans l'écosystème.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DAX_DIR = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\DAX")
WAL_FILE = DAX_DIR / "pointeur-wal" / "pointeur-wal.jsonl"


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_wal_entry(
    pointer_id: str,
    action: str,
    target: str,
    risk_level: str,
    actor: str = "system",
    reason: str = "",
    validation_hash: str = "",
) -> str:
    """Écrit une entrée WAL pour une opération sur un pointeur.

    Args:
        pointer_id: identifiant du pointeur
        action: type d'action (create_pointer, update_pointer, delete_pointer,
                validate_pointer, invalidate_pointer, repair_pointer)
        target: cible pointée
        risk_level: niveau de risque (vert, jaune, rouge)
        actor: acteur ayant effectué l'action
        reason: raison de l'action
        validation_hash: hash de validation (SHA-256)

    Returns:
        hash SHA-256 de l'entrée WAL
    """
    timestamp = datetime.now(timezone.utc).isoformat()

    entry: dict[str, Any] = {
        "timestamp_utc": timestamp,
        "entity_id": pointer_id,
        "entity_type": "pointer",
        "action": action,
        "target": target,
        "risk_level": risk_level,
        "actor": actor,
        "reason": reason,
        "validation_hash": validation_hash,
    }

    entry_text = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    entry_hash = _sha256(entry_text)
    entry["hash_sha256"] = entry_hash

    WAL_FILE.parent.mkdir(parents=True, exist_ok=True)
    with WAL_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return entry_hash


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Écriture d'entrée WAL pour pointeur")
    parser.add_argument("--pointer-id", required=True, help="Identifiant du pointeur")
    parser.add_argument("--action", required=True, help="Type d'action")
    parser.add_argument("--target", required=True, help="Cible pointée")
    parser.add_argument("--risk-level", required=True, help="Niveau de risque")
    parser.add_argument("--actor", default="system", help="Acteur")
    parser.add_argument("--reason", default="", help="Raison")
    parser.add_argument("--validation-hash", default="", help="Hash de validation")
    args = parser.parse_args()

    h = write_wal_entry(
        pointer_id=args.pointer_id,
        action=args.action,
        target=args.target,
        risk_level=args.risk_level,
        actor=args.actor,
        reason=args.reason,
        validation_hash=args.validation_hash,
    )
    print(f"Entrée WAL enregistrée: hash={h}")
    print(f"Fichier: {WAL_FILE}")
