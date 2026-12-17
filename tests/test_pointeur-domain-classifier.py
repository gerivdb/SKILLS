#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le classificateur de domaine du pointeur (pointeur-domain-classifier.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_domain_classifier import classify_rule


def test_operational_rule():
    """Une règle opérationnelle (push feat/*) doit être classée opérationnelle."""
    result = classify_rule("push_feat_branch")
    assert result["domain"] == "operationnel"
    assert result["hitl_required"] is False
    assert result["process"] == "chemin_dore"


def test_strategic_rule():
    """Une règle stratégique (changement de stack) doit être classée stratégique."""
    result = classify_rule("change_stack")
    assert result["domain"] == "strategique"
    assert result["hitl_required"] is True
    assert result["process"] == "adr_complet"


def test_unknown_rule():
    """Une règle inconnue doit être classée inconnue avec HITL par défaut."""
    result = classify_rule("unknown_rule_xyz")
    assert result["domain"] == "inconnu"
    assert result["hitl_required"] is True


if __name__ == "__main__":
    test_operational_rule()
    test_strategic_rule()
    test_unknown_rule()
    print("Tous les tests de classificateur de domaine ont réussi.")
