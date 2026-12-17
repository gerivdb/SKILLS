#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le validateur de chaîne de pointeurs (pointeur-chain-validator.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_chain_validator import validate_pointer_chain


def test_valid_pointer_no_chain():
    """Un pointeur normal ne doit pas générer d'erreur de chaîne."""
    pointer = {
        "id": "ptr-001",
        "type": "document-ref",
        "chain": False,
    }
    result = validate_pointer_chain(pointer)
    assert result["valid"] is True
    assert len(result["errors"]) == 0


def test_chain_pointer_with_valid_type():
    """Un pointeur avec chain=true et type document-ref est valide."""
    pointer = {
        "id": "ptr-002",
        "type": "document-ref",
        "chain": True,
    }
    result = validate_pointer_chain(pointer)
    assert result["valid"] is True


def test_chain_pointer_with_invalid_type():
    """Un pointeur avec chain=true mais type non document-ref est invalide."""
    pointer = {
        "id": "ptr-003",
        "type": "file-path",
        "chain": True,
    }
    result = validate_pointer_chain(pointer)
    assert result["valid"] is False
    assert len(result["errors"]) > 0


if __name__ == "__main__":
    test_valid_pointer_no_chain()
    test_chain_pointer_with_valid_type()
    test_chain_pointer_with_invalid_type()
    print("Tous les tests de validateur de chaîne de pointeur ont réussi.")
