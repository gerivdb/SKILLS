#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le moteur de réparation de pointeurs (pointeur-repair-engine.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_repair_engine import PointerRepairEngine


def test_repair_with_substitution():
    """Un pointeur avec cible rompu doit pouvoir être réparé par substitution."""
    engine = PointerRepairEngine()
    pointer = {
        "id": "ptr-001",
        "target": "ADR-001",
        "status": "broken",
    }
    result = engine.repair_pointer(pointer, alternative_target="ADR-002")
    assert result["repaired"] is True
    assert result["pointer_id"] == "ptr-001"
    assert result["action"] == "substituted"
    assert result["new_target"] == "ADR-002"


def test_repair_without_substitution_marks_stale():
    """Un pointeur sans substitution possible doit être marqué comme obsolète."""
    engine = PointerRepairEngine()
    pointer = {
        "id": "ptr-002",
        "target": "ADR-002",
        "status": "broken",
    }
    result = engine.repair_pointer(pointer, alternative_target=None)
    assert result["repaired"] is False
    assert result["pointer_id"] == "ptr-002"
    assert result["action"] == "marked_stale"


def test_repair_engine_tracks_repairs():
    """Le moteur de réparation doit tracker toutes les réparations effectuées."""
    engine = PointerRepairEngine()
    engine.repair_pointer({"id": "ptr-001", "target": "ADR-001", "status": "broken"}, alternative_target="ADR-002")
    engine.repair_pointer({"id": "ptr-002", "target": "ADR-002", "status": "broken"}, alternative_target=None)
    repairs = engine.get_repairs()
    assert len(repairs) == 2
    assert repairs[0]["pointer_id"] == "ptr-001"
    assert repairs[0]["action"] == "substituted"
    assert repairs[1]["pointer_id"] == "ptr-002"
    assert repairs[1]["action"] == "marked_stale"


if __name__ == "__main__":
    test_repair_with_substitution()
    test_repair_without_substitution_marks_stale()
    test_repair_engine_tracks_repairs()
    print("Tous les tests de réparation de pointeur ont réussi.")
