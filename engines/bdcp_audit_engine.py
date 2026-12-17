#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bdcp-audit-engine.py — Journal d'audit des opérations BDCP.

Écrit dans L1-INFRA/DAX/audit-trail-bdcp/audit-trail-bdcp.jsonl
Chaque entrée contient : timestamp UTC, hash SHA-256, acteur, opération, branche,
niveau de risque, décision (autorisé/refusé/overridé), raison de l'override le cas échéant.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DAX_DIR = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\DAX")
AUDIT_FILE = DAX_DIR / "audit-trail-bdcp" / "audit-trail-bdcp.jsonl"


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def log_override(
    actor: str,
    operation: str,
    branch: str,
    risk_level: str,
    reason: str,
    decision: str = "override",
    payload_hash: str | None = None,
    target: str | None = None,
    rule_version: str | None = None,
) -> str:
    """
    Enregistre une entrée d'audit pour une opération BDCP override ou refusée.

    Retourne le hash SHA-256 de l'entrée.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    entry: dict[str, Any] = {
        "timestamp_utc": timestamp,
        "actor": actor,
        "operation": operation,
        "branch": branch,
        "risk_level": risk_level,
        "decision": decision,
        "reason": reason,
        "payload_hash": payload_hash,
        "target": target,
        "rule_version": rule_version,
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
    branch: str,
    risk_level: str,
    decision: str,
    reason: str = "",
    payload_hash: str | None = None,
    target: str | None = None,
    rule_version: str | None = None,
) -> str:
    """
    Enregistre une entrée d'audit pour une décision BDCP (autorisé, refusé, overridé).
    """
    return log_override(
        actor=actor,
        operation=operation,
        branch=branch,
        risk_level=risk_level,
        reason=reason,
        decision=decision,
        payload_hash=payload_hash,
        target=target,
        rule_version=rule_version,
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BDCP audit engine")
    parser.add_argument("--actor", required=True, help="Acteur de l'opération")
    parser.add_argument("--operation", required=True, help="Type d'opération")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--risk-level", required=True, help="Niveau de risque (vert/jaune/rouge)")
    parser.add_argument("--decision", required=True, help="Décision (autorise/refuse/override)")
    parser.add_argument("--reason", default="", help="Raison de la décision/override")
    parser.add_argument("--payload-hash", default="", help="Hash SHA-256 du payload (pointeur) audité")
    parser.add_argument("--target", default="", help="Cible désignée par le pointeur")
    parser.add_argument("--rule-version", default="", help="Version de la règle de gate appliquée")
    args = parser.parse_args()

    h = log_decision(
        actor=args.actor,
        operation=args.operation,
        branch=args.branch,
        risk_level=args.risk_level,
        decision=args.decision,
        reason=args.reason,
        payload_hash=args.payload_hash or None,
        target=args.target or None,
        rule_version=args.rule_version or None,
    )
    print(f"Entrée d'audit enregistrée: hash={h}")
    print(f"Fichier: {AUDIT_FILE}")
