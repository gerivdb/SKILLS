#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-mapping.py — Mappe les pointeurs vers l'infrastructure M3 (PIANO, WAL, etc.).

Traduit les pointeurs BDCP en entités M3 compatibles pour le système de gestion
causale et la WAL (Write-Ahead Log).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


def map_pointer_to_m3(pointer: dict[str, Any]) -> dict[str, Any]:
    """Mappe un pointeur vers une entité M3 compatible.

    Args:
        pointer: dictionnaire représentant un pointeur

    Returns:
        dict avec l'entité M3 correspondante
    """
    pointer_id = pointer.get("id", "inconnu")
    target = pointer.get("target", "")
    target_repo = pointer.get("target_repo", "")
    target_path = pointer.get("target_path", "")
    status = pointer.get("status", "unknown")
    created_at = pointer.get("created_at", "")

    m3_entity: dict[str, Any] = {
        "entity_id": pointer_id,
        "entity_type": "pointer",
        "entity_kind": pointer.get("type", "document-ref"),
        "target_id": target,
        "target_repo": target_repo,
        "target_path": target_path,
        "resolution_mode": pointer.get("resolution_mode", "static"),
        "validation_mode": pointer.get("validation_mode", "hash"),
        "status": status,
        "created_at": created_at,
        "created_by": pointer.get("created_by", "system"),
        "last_verified_at": pointer.get("last_verified_at"),
        "chain": pointer.get("chain", False),
        "wal_entry": {
            "action": "create_pointer",
            "entity_id": pointer_id,
            "entity_type": "pointer",
            "timestamp": pointer.get("created_at", ""),
            "hash": pointer.get("validation_value", ""),
        },
    }

    return m3_entity


def map_pointers_to_m3(pointers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Mappe une liste de pointeurs vers des entités M3.

    Args:
        pointers: liste de dictionnaires de pointeurs

    Returns:
        liste d'entités M3
    """
    return [map_pointer_to_m3(p) for p in pointers]


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            pointers = json.load(f)
    else:
        pointers = json.load(sys.stdin)

    result = map_pointers_to_m3(pointers)
    print(json.dumps(result, ensure_ascii=False, indent=2))
