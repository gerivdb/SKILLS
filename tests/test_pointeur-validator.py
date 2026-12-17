#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le validateur de pointeurs (pointeur-validator.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_validator import validate_pointer


def test_valid_pointer_bijective():
    """Un pointeur avec bijectivité stricte doit être valide."""
    pointer = {
        "id": "ptr-001",
        "type": "document-ref",
        "target": "ADR-001",
        "bijective": True,
    }
    result = validate_pointer(pointer)
    assert result["valid"] is True
    assert len(result["errors"]) == 0


def test_pointer_without_bijectivity_invalid():
    """Un pointeur sans bijectivité doit être invalide."""
    pointer = {
        "id": "ptr-002",
        "type": "document-ref",
        "target": "ADR-002",
        "bijective": False,
    }
    result = validate_pointer(pointer)
    assert result["valid"] is False
    assert len(result["errors"]) > 0


def test_pointer_without_parent_invalid():
    """Un pointeur sans parent doit être invalide (rule: exactly one parent)."""
    pointer = {
        "id": "ptr-003",
        "type": "document-ref",
        "target": "ADR-003",
        "bijective": True,
        "has_parent": False,
    }
    result = validate_pointer(pointer)
    assert result["valid"] is False


def test_pointer_with_one_parent_valid():
    """Un pointeur avec exactement un parent doit être valide."""
    pointer = {
        "id": "ptr-004",
        "type": "document-ref",
        "target": "ADR-004",
        "bijective": True,
        "has_parent": True,
        "parent_count": 1,
    }
    result = validate_pointer(pointer)
    assert result["valid"] is True


def test_pointer_with_multiple_parents_invalid():
    """Un pointeur avec plusieurs parents doit être invalide."""
    pointer = {
        "id": "ptr-005",
        "type": "document-ref",
        "target": "ADR-005",
        "bijective": True,
        "has_parent": True,
        "parent_count": 2,
    }
    result = validate_pointer(pointer)
    assert result["valid"] is False


if __name__ == "__main__":
    test_valid_pointer_bijective()
    test_pointer_without_bijectivity_invalid()
    test_pointer_without_parent_invalid()
    test_pointer_with_one_parent_valid()
    test_pointer_with_multiple_parents_invalid()
    print("Tous les tests de validation de pointeur ont réussi.")
