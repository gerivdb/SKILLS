#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-audit-engine.py — Journal d'audit des opérations sur les pointeurs.

Écrit dans L1-INFRA/DAX/pointeur-audit/pointeur-audit.jsonl
Chaque entrée contient : timestamp UTC, hash SHA-256, acteur, opération,
branche, niveau de risque, décision (autorisé/refusé/overridé), raison.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DAX_DIR = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\DAX")
AUDIT_FILE = DAX_DIR / "pointeur-audit" / "pointeur-audit.jsonl"


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def log_override(
    actor: str,
    operation: str,
    target: str,
    risk_level: str,
    reason: str,
    decision: str = "override",
) -> str:
    """
    Enregistre une entrée d'audit pour une opération sur un pointeur override ou refusée.

    Retourne le hash SHA-256 de l'entrée.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    entry: dict[str, Any] = {
        "timestamp_utc": timestamp,
        "actor": actor,
        "operation": operation,
        "target": target,
        "risk_level": risk_level,
        "decision": decision,
        "reason": reason,
    }
    entry_text = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    entry_hash = _sha256(entry_text)
    entry["hash_sha256"] = entry_hash

    AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return entry_hash


def log_decision(
    actor: str,
    operation: str,
    target: str,
    risk_level: str,
    decision: str,
    reason: str = "",
) -> str:
    """
    Enregistre une entrée d'audit pour une décision sur un pointeur
    (autorisé, refusé, overridé).
    """
    return log_override(
        actor=actor,
        operation=operation,
        target=target,
        risk_level=risk_level,
        reason=reason,
        decision=decision,
    )


def audit_pointer(pointer: dict[str, Any]) -> dict[str, Any]:
    """Valide un pointeur et retourne un résultat d'audit.

    Retourne un dict avec :
    - pointer_id: id du pointeur
    - decision: "autorise" ou "refuse"
    - risk_level: niveau de risque du pointeur
    - hash: hash SHA-256 de l'entrée d'audit
    """
    risk_level = pointer.get("risk_level", "vert")
    statut = pointer.get("statut", pointer.get("status", "valide"))
    decision = "valid" if statut == "valid" else "invalid"
    reason = f"Validation pointer {pointer.get('id', 'inconnu')}"
    h = log_decision(
        actor=pointer.get("acteur", "system"),
        operation="validate_pointer",
        target=pointer.get("target", ""),
        risk_level=risk_level,
        decision=decision,
        reason=reason,
    )
    return {
        "pointer_id": pointer.get("id", "inconnu"),
        "decision": decision,
        "risk_level": risk_level,
        "hash": h,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Engine d'audit des pointeurs BDCP")
    parser.add_argument("--actor", required=True, help="Acteur de l'opération")
    parser.add_argument("--operation", required=True, help="Type d'opération")
    parser.add_argument("--target", required=True, help="Cible pointée")
    parser.add_argument("--risk-level", required=True, help="Niveau de risque (vert/jaune/rouge)")
    parser.add_argument("--decision", required=True, help="Décision (autorise/refuse/override)")
    parser.add_argument("--reason", default="", help="Raison de la décision/override")
    args = parser.parse_args()

    h = log_decision(
        actor=args.actor,
        operation=args.operation,
        target=args.target,
        risk_level=args.risk_level,
        decision=args.decision,
        reason=args.reason,
    )
    print(f"Entrée d'audit enregistrée: hash={h}")
    print(f"Fichier: {AUDIT_FILE}")
