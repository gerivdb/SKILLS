#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bdcp-risk-engine.py — Engine de gouvernance BDCP basé sur le risque.

Retourne le niveau de risque (vert/jaune/rouge) pour une opération donnée
sur une branche donnée. Appelé par dispatcher_gaps.py et implementer_v2.py
avant tout clapet BDCP.

Niveaux :
- vert   : pré-approuvé, clapet ouvert, pas de HITL (ex: feat/*)
- jaune  : revue légère, revue asynchrone, pas de blocage synchro
- rouge  : HITL obligatoire, clapet fermé (ex: main, config système, cross-repo, API tiers)
"""

from __future__ import annotations

from typing import Final

# Branches à haut risque (clapet fermé par défaut)
PROTECTED_BRANCHES: Final[frozenset[str]] = frozenset({"main", "master"})

# Opérations à haut risque (clapet fermé par défaut)
HIGH_RISK_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "config_system",
        "cross_repo",
        "api_third_party",
        "suppression_repo",
        "suppression_branch_protected",
        "force_push",
    }
)

# Préfixes de branches à faible risque (pré-approuvés)
LOW_RISK_BRANCH_PREFIXES: Final[tuple[str, ...]] = ("feat/",)


def get_risk_level(branch: str, operation: str) -> str:
    """
    Détermine le niveau de risque d'une opération sur une branche.

    Args:
        branch: nom de la branche cible (ex: "feat/kilo-modes-deblocage-bdcp-push")
        operation: type d'opération (ex: "push", "config_system", "cross_repo")

    Returns:
        "vert", "jaune" ou "rouge"
    """
    # Règle 1 : branches protégées → rouge
    if branch in PROTECTED_BRANCHES:
        return "rouge"

    # Règle 2 : préfixes à faible risque → vert
    if branch.startswith(LOW_RISK_BRANCH_PREFIXES):
        return "vert"

    # Règle 3 : opérations à haut risque → rouge
    if operation in HIGH_RISK_OPERATIONS:
        return "rouge"

    # Règle 4 : par défaut → jaune (revue légère)
    return "jaune"


def is_clapet_required(branch: str, operation: str) -> bool:
    """
    Retourne True si le clapet BDCP doit être ouvert (HITL requis).

    Le clapet est requis pour les opérations de niveau rouge.
    """
    return get_risk_level(branch, operation) == "rouge"


def is_hotl_allowed(branch: str, operation: str) -> bool:
    """
    Retourne True si l'opération est autorisée en mode HOTL (sans clapet).

    Autorisé pour les opérations de niveau vert (pré-approuvées).
    """
    return get_risk_level(branch, operation) == "vert"


def is_review_light(branch: str, operation: str) -> bool:
    """
    Retourne True si l'opération nécessite une revue légère (jaune).
    """
    return get_risk_level(branch, operation) == "jaune"


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        print("Usage: python bdcp-risk-engine.py <branch> <operation>")
        sys.exit(1)

    branch = sys.argv[1]
    operation = sys.argv[2]
    level = get_risk_level(branch, operation)
    print(f"branch={branch} operation={operation} risk_level={level}")
    print(f"clapet_required={is_clapet_required(branch, operation)}")
    print(f"hotl_allowed={is_hotl_allowed(branch, operation)}")
    print(f"review_light={is_review_light(branch, operation)}")
