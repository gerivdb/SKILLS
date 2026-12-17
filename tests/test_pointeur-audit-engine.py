#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le moteur d'audit des pointeurs (pointeur-audit-engine.py)."""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_audit_engine import audit_pointer


def test_audit_valid_pointer():
    """Un pointeur valide doit générer une entrée d'audit avec statut 'valide'."""
    pointer = {
        "id": "ptr-001",
        "target": "ADR-001",
        "bijective": True,
        "status": "valid",
    }
    result = audit_pointer(pointer)
    assert result["pointer_id"] == "ptr-001"
    assert result["decision"] == "valid"
    assert "hash" in result


def test_audit_invalid_pointer():
    """Un pointeur invalide doit générer une entrée d'audit avec statut 'invalid'."""
    pointer = {
        "id": "ptr-002",
        "target": "ADR-002",
        "bijective": False,
        "status": "invalid",
    }
    result = audit_pointer(pointer)
    assert result["pointer_id"] == "ptr-002"
    assert result["decision"] == "invalid"


def test_audit_record_has_hash():
    """Chaque entrée d'audit doit contenir un hash SHA-256."""
    pointer = {
        "id": "ptr-003",
        "target": "ADR-003",
        "bijective": True,
        "status": "valid",
    }
    result = audit_pointer(pointer)
    assert "hash" in result
    assert len(result["hash"]) == 64  # SHA-256 hex length


if __name__ == "__main__":
    test_audit_valid_pointer()
    test_audit_invalid_pointer()
    test_audit_record_has_hash()
    print("Tous les tests d'audit de pointeur ont réussi.")
