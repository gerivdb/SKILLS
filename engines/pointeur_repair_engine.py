#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-repair-engine.py — Moteur de réparation des pointeurs orphelins.

Détecte et répare les pointeurs dont la cible est inaccessible :
- Remplace la cible par une cible de substitution si disponible
- Marque le pointeur comme obsolète si aucune substitution possible
- Génère un rapport de réparation
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

GOVERNANCE_HUB = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")


class PointerRepairEngine:
    """Moteur de réparation des pointeurs BDCP."""

    def __init__(self):
        self.repairs: list[dict[str, Any]] = []

    def repair_pointer(
        self,
        pointer: dict[str, Any],
        alternative_target: str | None = None,
    ) -> dict[str, Any]:
        """Répare un pointeur rompu.

        Args:
            pointer: dictionnaire du pointeur à réparer
            alternative_target: cible de substitution (optionnel)

        Returns:
            dict avec le résultat de la réparation
        """
        pointer_id = pointer.get("id", "inconnu")
        target = pointer.get("target", "")

        if alternative_target:
            # Remplacer la cible
            repaired = {
                **pointer,
                "target": alternative_target,
                "status": "valid",
                "last_verified_at": None,  # À re-valider
                "repair_reason": f"Cible originale {target} remplacée par {alternative_target}",
            }
            self.repairs.append(
                {
                    "pointer_id": pointer_id,
                    "original_target": target,
                    "repaired_target": alternative_target,
                    "action": "substituted",
                }
            )
            return {
                "repaired": True,
                "pointer_id": pointer_id,
                "action": "substituted",
                "new_target": alternative_target,
            }

        # Pas de substitution possible : marquer comme obsolète
        repaired = {
            **pointer,
            "status": "stale",
            "repair_reason": f"Cible {target} introuvable, aucune substitution",
        }
        self.repairs.append(
            {
                "pointer_id": pointer_id,
                "original_target": target,
                "repaired_target": None,
                "action": "marked_stale",
            }
        )
        return {
            "repaired": False,
            "pointer_id": pointer_id,
            "action": "marked_stale",
            "reason": f"Cible {target} introuvable",
        }

    def get_repairs(self) -> list[dict[str, Any]]:
        """Retourne toutes les réparations effectuées."""
        return self.repairs.copy()


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            pointer = json.load(f)
    else:
        pointer = json.load(sys.stdin)

    engine = PointerRepairEngine()
    result = engine.repair_pointer(pointer, alternative_target=None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
