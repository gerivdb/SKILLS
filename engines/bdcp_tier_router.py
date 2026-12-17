#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bdcp-tier-router.py — Routage des opérations BDCP par niveau d'autorité.

Route chaque opération vers le bon niveau d'autorité (N1, N2, N3) selon le citizen
émetteur et le type d'opération, tel que défini dans
GOVERNANCE-HUB/ADR/ADR-2026-12-17-009-pointeur-tiered-decisions.md.

Niveaux :
- N1 (agent autonome) : opérations feat/*, nettoyage, refactor interne — automatique
- N2 (lead technique) : modifications architecture, nouveaux outils, dépendances majeures — revue asynchrone
- N3 (gouvernance) : changement de stack, fermeture repo, modification règle gouvernance — HITL explicite
"""

from __future__ import annotations

from typing import Final

# Citizens de niveau 1 (autonome)
TIER1_CITIZENS: Final[frozenset[str]] = frozenset({"cube-a-citizen", "cube-u-citizen"})

# Citizens de niveau 2 (revue asynchrone)
TIER2_CITIZENS: Final[frozenset[str]] = frozenset({"keep-sync-citizen"})

# Préfixes de branches de niveau 1 (autonome)
TIER1_BRANCH_PREFIXES: Final[tuple[str, ...]] = ("feat/",)

# Opérations de niveau 3 (HITL explicite)
TIER3_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "changement_stack",
        "fermeture_repo",
        "modification_regle_gouvernance",
        "suppression_repo",
        "config_systeme",
    }
)


def route_operation(citizen: str, branch: str, operation: str) -> dict[str, Any]:
    """
    Route une opération vers le bon niveau d'autorité.

    Retourne un dict avec :
    - tier: int (1, 2 ou 3)
    - authority: str (autonome / revue_asynchrone / hitl_explicite)
    - authorized: bool (True si N1 ou N2, False si N3 sans override)
    - reason: str
    """
    from typing import Any

    # Règle N3 : opérations de gouvernance → HITL explicite
    if operation in TIER3_OPERATIONS:
        return {
            "tier": 3,
            "authority": "hitl_explicite",
            "authorized": False,
            "reason": f"Opération {operation} de niveau 3 — HITL requis (mots-clés BDCP)",
        }

    # Règle N2 : citizen de niveau 2 → revue asynchrone
    if citizen in TIER2_CITIZENS:
        return {
            "tier": 2,
            "authority": "revue_asynchrone",
            "authorized": True,
            "reason": f"Citizen {citizen} de niveau 2 — revue asynchrone, pas de blocage synchro",
        }

    # Règle N1 : branches feat/* → autonome
    if branch.startswith(TIER1_BRANCH_PREFIXES):
        return {
            "tier": 1,
            "authority": "autonome",
            "authorized": True,
            "reason": f"Branche {branch} de niveau 1 — autonome, pas de HITL",
        }

    # Règle N1 : citizen de niveau 1 → autonome
    if citizen in TIER1_CITIZENS:
        return {
            "tier": 1,
            "authority": "autonome",
            "authorized": True,
            "reason": f"Citizen {citizen} de niveau 1 — autonome, pas de HITL",
        }

    # Par défaut : niveau 2 (revue asynchrone)
    return {
        "tier": 2,
        "authority": "revue_asynchrone",
        "authorized": True,
        "reason": f"Citizen {citizen} non classé — niveau 2 par défaut, revue asynchrone",
    }


if __name__ == "__main__":
    import argparse
    from typing import Any

    parser = argparse.ArgumentParser(description="BDCP tier router")
    parser.add_argument("--citizen", required=True, help="Citizen émetteur")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--operation", required=True, help="Type d'opération")
    args = parser.parse_args()

    result = route_operation(citizen=args.citizen, branch=args.branch, operation=args.operation)
    print(json.dumps(result, ensure_ascii=False, indent=2))
