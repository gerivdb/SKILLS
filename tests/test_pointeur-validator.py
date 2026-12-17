#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le validateur de pointeurs (pointeur-validator.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_validator import validate_pointer


def _base_pointer(**overrides):
    """Pointeur de base strict : cible, type, bijectivité et un parent renseignés."""
    pointer = {
        "id": "ptr-001",
        "type": "document-ref",
        "target": "ADR-001",
        "target_path": "ADR/ADR-001.md",
        "resolution_mode": "static",
        "validation_mode": "hash",
        "bijective": True,
        "has_parent": True,
        "parent_count": 1,
        "status": "valid",
    }
    pointer.update(overrides)
    return pointer


def test_valid_pointer_bijective():
    """Un pointeur bijectif avec exactement un parent et cible renseignée est valide."""
    result = validate_pointer(_base_pointer())
    assert result["valid"] is True
    assert len(result["errors"]) == 0


def test_pointer_without_bijectivity_invalid():
    """Un pointeur sans bijectivité est invalide (IS-6)."""
    result = validate_pointer(_base_pointer(bijective=False))
    assert result["valid"] is False
    assert len(result["errors"]) > 0


def test_pointer_without_parent_invalid():
    """Un pointeur bijectif sans parent est invalide (IS-7)."""
    result = validate_pointer(_base_pointer(has_parent=False))
    assert result["valid"] is False


def test_pointer_with_one_parent_valid():
    """Un pointeur bijectif avec exactement un parent est valide (IS-7)."""
    result = validate_pointer(_base_pointer(has_parent=True, parent_count=1))
    assert result["valid"] is True


def test_pointer_with_multiple_parents_invalid():
    """Un pointeur bijectif avec plusieurs parents est invalide (IS-7)."""
    result = validate_pointer(_base_pointer(parent_count=2))
    assert result["valid"] is False


def test_pointer_without_target_path_invalid():
    """Un pointeur sans cible (target_path) est invalide (IS-8)."""
    result = validate_pointer(_base_pointer(target_path=""))
    assert result["valid"] is False


def test_pointer_without_type_invalid():
    """Un pointeur sans type est invalide (IS-9)."""
    result = validate_pointer(_base_pointer(type=""))
    assert result["valid"] is False


if __name__ == "__main__":
    test_valid_pointer_bijective()
    test_pointer_without_bijectivity_invalid()
    test_pointer_without_parent_invalid()
    test_pointer_with_one_parent_valid()
    test_pointer_with_multiple_parents_invalid()
    test_pointer_without_target_path_invalid()
    test_pointer_without_type_invalid()
    print("Tous les tests de validation de pointeur ont réussi.")
