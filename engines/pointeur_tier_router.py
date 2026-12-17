#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-tier-router.py — Routage des opérations BDCP par niveau d'autorité.

Route chaque opération vers le bon niveau d'autorité (N1, N2, N3) selon le citizen
émetteur et le type d'opération.
"""

from __future__ import annotations

from typing import Final

TIER1_CITIZENS: Final[frozenset[str]] = frozenset({"cube-a-citizen", "cube-u-citizen"})
TIER2_CITIZENS: Final[frozenset[str]] = frozenset({"keep-sync-citizen"})
TIER1_BRANCH_PREFIXES: Final[tuple[str, ...]] = ("feat/",)

TIER3_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "changement_stack",
        "change_stack",
        "fermeture_repo",
        "modification_regle_gouvernance",
        "suppression_repo",
        "config_systeme",
    }
)


def route_operation(citizen: str, branch: str, operation: str) -> dict[str, Any]:
    from typing import Any

    if operation in TIER3_OPERATIONS:
        return {
            "tier": 3,
            "authority": "hitl_explicite",
            "authorized": False,
            "reason": f"Opération {operation} de niveau 3 — HITL requis (mots-clés BDCP)",
        }

    if citizen in TIER2_CITIZENS:
        return {
            "tier": 2,
            "authority": "revue_asynchrone",
            "authorized": True,
            "reason": f"Citizen {citizen} de niveau 2 — revue asynchrone, pas de blocage synchro",
        }

    if branch.startswith(TIER1_BRANCH_PREFIXES):
        return {
            "tier": 1,
            "authority": "autonome",
            "authorized": True,
            "reason": f"Branche {branch} de niveau 1 — autonome, pas de HITL",
        }

    if citizen in TIER1_CITIZENS:
        return {
            "tier": 1,
            "authority": "autonome",
            "authorized": True,
            "reason": f"Citizen {citizen} de niveau 1 — autonome, pas de HITL",
        }

    return {
        "tier": 2,
        "authority": "revue_asynchrone",
        "authorized": True,
        "reason": f"Citizen {citizen} non classé — niveau 2 par défaut, revue asynchrone",
    }


if __name__ == "__main__":
    import argparse
    import json
    from typing import Any

    parser = argparse.ArgumentParser(description="BDCP tier router")
    parser.add_argument("--citizen", required=True, help="Citizen émetteur")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--operation", required=True, help="Type d'opération")
    args = parser.parse_args()

    result = route_operation(citizen=args.citizen, branch=args.branch, operation=args.operation)
    print(json.dumps(result, ensure_ascii=False, indent=2))
