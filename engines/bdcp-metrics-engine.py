#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bdcp-metrics-engine.py — Comptage et stockage des métriques BDCP.

Écrit dans L1-INFRA/DAX/bdcp-metrics/bdcp-metrics.jsonl
Chaque entrée contient : timestamp UTC, type d'événement (ouverture_clapet, fermeture_clapet,
push_autorise, push_refuse, override, mer...), branche, niveau de risque, durée de blocage.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DAX_DIR = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\DAX")
METRICS_FILE = DAX_DIR / "bdcp-metrics" / "bdcp-metrics.jsonl"


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def record_event(
    event_type: str,
    branch: str,
    risk_level: str,
    actor: str = "system",
    block_duration_seconds: int | None = None,
    reason: str = "",
) -> str:
    """
    Enregistre un événement métrique BDCP.

    Retourne le hash SHA-256 de l'entrée.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    entry: dict[str, Any] = {
        "timestamp_utc": timestamp,
        "event_type": event_type,
        "branch": branch,
        "risk_level": risk_level,
        "actor": actor,
        "block_duration_seconds": block_duration_seconds,
        "reason": reason,
    }
    entry_text = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    entry_hash = _sha256(entry_text)
    entry["hash_sha256"] = entry_hash

    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with METRICS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return entry_hash


def record_clapet_open(branch: str, actor: str = "system") -> str:
    return record_event(
        event_type="ouverture_clapet",
        branch=branch,
        risk_level="rouge",
        actor=actor,
    )


def record_clapet_close(branch: str, actor: str = "system") -> str:
    return record_event(
        event_type="fermeture_clapet",
        branch=branch,
        risk_level="rouge",
        actor=actor,
    )


def record_push_authorized(branch: str, risk_level: str, actor: str = "system") -> str:
    return record_event(
        event_type="push_autorise",
        branch=branch,
        risk_level=risk_level,
        actor=actor,
    )


def record_push_refused(branch: str, risk_level: str, actor: str = "system", reason: str = "") -> str:
    return record_event(
        event_type="push_refuse",
        branch=branch,
        risk_level=risk_level,
        actor=actor,
        reason=reason,
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BDCP metrics engine")
    parser.add_argument("--event-type", required=True, help="Type d'événement")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--risk-level", required=True, help="Niveau de risque")
    parser.add_argument("--actor", default="system", help="Acteur")
    parser.add_argument("--block-duration-seconds", type=int, default=None, help="Durée de blocage en secondes")
    parser.add_argument("--reason", default="", help="Raison")
    args = parser.parse_args()

    h = record_event(
        event_type=args.event_type,
        branch=args.branch,
        risk_level=args.risk_level,
        actor=args.actor,
        block_duration_seconds=args.block_duration_seconds,
        reason=args.reason,
    )
    print(f"Entrée métrique enregistrée: hash={h}")
    print(f"Fichier: {METRICS_FILE}")
