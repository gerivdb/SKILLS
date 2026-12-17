#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le moteur de détection de cycle de pointeur (pointeur-graph-engine.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_graph_engine import PointerGraphEngine


def test_no_cycle_simple():
    """Un graphe sans cycle ne doit pas retourner de cycle."""
    engine = PointerGraphEngine()
    engine.add_pointer("ptr-001", "ADR-001")
    engine.add_pointer("ptr-002", "ADR-002")
    engine.add_edge("ptr-001", "ptr-002")
    cycles = engine.detect_cycles()
    assert len(cycles) == 0


def test_simple_cycle_detected():
    """Un cycle simple A->B->A doit être détecté."""
    engine = PointerGraphEngine()
    engine.add_pointer("ptr-001", "ADR-001")
    engine.add_pointer("ptr-002", "ADR-002")
    engine.add_edge("ptr-001", "ptr-002")
    engine.add_edge("ptr-002", "ptr-001")
    cycles = engine.detect_cycles()
    assert len(cycles) >= 1


def test_duplicate_targets_detected():
    """Deux pointeurs vers la même cible doivent être détectés comme doublons."""
    engine = PointerGraphEngine()
    engine.add_pointer("ptr-001", "ADR-001")
    engine.add_pointer("ptr-002", "ADR-001")
    duplicates = engine.detect_duplicate_targets()
    assert "ADR-001" in duplicates
    assert len(duplicates["ADR-001"]) == 2


def test_orphan_pointers():
    """Un pointeur sans parent doit être détecté comme orphelin."""
    engine = PointerGraphEngine()
    engine.add_pointer("ptr-001", "ADR-001")
    engine.add_pointer("ptr-002", "ADR-002")
    engine.add_edge("ptr-001", "ptr-002")
    orphans = engine.find_orphan_pointers()
    assert "ptr-001" in orphans
    assert "ptr-002" not in orphans


if __name__ == "__main__":
    test_no_cycle_simple()
    test_simple_cycle_detected()
    test_duplicate_targets_detected()
    test_orphan_pointers()
    print("Tous les tests de graphe de pointeur ont réussi.")
