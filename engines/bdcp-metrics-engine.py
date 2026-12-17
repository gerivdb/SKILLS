#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-metrics-engine.py — Comptage et stockage des métriques des pointeurs.

Écrit dans L1-INFRA/DAX/pointeur-metrics/pointeur-metrics.jsonl
Chaque entrée contient : timestamp UTC, type d'événement (création_pointeur,
validation_pointeur, refus_pointeur, override_pointeur), branche, niveau de risque,
acteur, durée de blocage, raison.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DAX_DIR = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\DAX")
METRICS_FILE = DAX_DIR / "pointeur-metrics" / "pointeur-metrics.jsonl"


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def record_event(
    event_type: str,
    target: str,
    risk_level: str,
    actor: str = "system",
    block_duration_seconds: int | None = None,
    reason: str = "",
) -> str:
    """
    Enregistre un événement métrique des pointeurs BDCP.

    Retourne le hash SHA-256 de l'entrée.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    entry: dict[str, Any] = {
        "timestamp_utc": timestamp,
        "event_type": event_type,
        "target": target,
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


def record_pointer_created(target: str, risk_level: str, actor: str = "system") -> str:
    return record_event(
        event_type="creation_pointeur",
        target=target,
        risk_level=risk_level,
        actor=actor,
    )


def record_pointer_validated(target: str, risk_level: str, actor: str = "system") -> str:
    return record_event(
        event_type="validation_pointeur",
        target=target,
        risk_level=risk_level,
        actor=actor,
    )


def record_pointer_refused(target: str, risk_level: str, actor: str = "system", reason: str = "") -> str:
    return record_event(
        event_type="refus_pointeur",
        target=target,
        risk_level=risk_level,
        actor=actor,
        reason=reason,
    )


def record_pointer_override(target: str, risk_level: str, actor: str = "system", reason: str = "") -> str:
    return record_event(
        event_type="override_pointeur",
        target=target,
        risk_level=risk_level,
        actor=actor,
        reason=reason,
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Engine de métriques des pointeurs BDCP")
    parser.add_argument("--event-type", required=True, help="Type d'événement")
    parser.add_argument("--target", required=True, help="Cible pointée")
    parser.add_argument("--risk-level", required=True, help="Niveau de risque")
    parser.add_argument("--actor", default="system", help="Acteur")
    parser.add_argument("--block-duration-seconds", type=int, default=None, help="Durée de blocage en secondes")
    parser.add_argument("--reason", default="", help="Raison")
    args = parser.parse_args()

    h = record_event(
        event_type=args.event_type,
        target=args.target,
        risk_level=args.risk_level,
        actor=args.actor,
        block_duration_seconds=args.block_duration_seconds,
        reason=args.reason,
    )
    print(f"Entrée métrique enregistrée: hash={h}")
    print(f"Fichier: {METRICS_FILE}")
