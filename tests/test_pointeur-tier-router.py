#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le routeur de niveau d'autorité (pointeur-tier-router.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_tier_router import route_operation


def test_tier1_feature_branch():
    """Une branche feat/* doit être routée au niveau 1 (autonome)."""
    result = route_operation(citizen="cube-a-citizen", branch="feat/my-feature", operation="push")
    assert result["tier"] == 1
    assert result["authorized"] is True
    assert result["authority"] == "autonome"


def test_tier2_citizen():
    """Un citizen de niveau 2 doit être routé au niveau 2."""
    result = route_operation(citizen="keep-sync-citizen", branch="main", operation="deploy")
    assert result["tier"] == 2
    assert result["authorized"] is True
    assert result["authority"] == "revue_asynchrone"


def test_tier3_strategic_operation():
    """Une opération stratégique (modification règle gouvernance) doit être niveau 3."""
    result = route_operation(citizen="cube-a-citizen", branch="main", operation="change_stack")
    assert result["tier"] == 3
    assert result["authorized"] is False
    assert result["authority"] == "hitl_explicite"


def test_tier1_citizen():
    """Un citizen de niveau 1 doit être autonome même sur main."""
    result = route_operation(citizen="cube-a-citizen", branch="main", operation="deploy")
    assert result["tier"] == 1
    assert result["authorized"] is True
    assert result["authority"] == "autonome"


if __name__ == "__main__":
    test_tier1_feature_branch()
    test_tier2_citizen()
    test_tier3_strategic_operation()
    test_tier1_citizen()
    print("Tous les tests de routage de tier ont réussi.")
