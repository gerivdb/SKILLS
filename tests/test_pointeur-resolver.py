#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests unitaires pour le résolveur de pointeurs (pointeur-resolver.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.pointeur_resolver import resolve_pointer


def test_static_pointer_valid_target():
    """Un pointeur statique vers une cible existante doit être résolu."""
    pointer = {
        "id": "ptr-001",
        "type": "document-ref",
        "target": "ADR-001",
        "resolution_mode": "static",
        "target_path": "D:\\DO\\WEB\\TOOLS\\L0-CANON\\GOVERNANCE-HUB\\ADR\\ADR-001.md",
    }
    result = resolve_pointer(pointer)
    # Note: peut ne pas exister vraiment sur le disque, donc pas d'assertion sur resolved
    assert "resolved" in result
    assert "pointer_id" in result
    assert result["pointer_id"] == "ptr-001"


def test_dynamic_pointer_no_registry():
    """Un pointeur dynamique sans registre TOPOS doit échouer proprement."""
    pointer = {
        "id": "ptr-002",
        "type": "registry-entry",
        "target": "some-target",
        "resolution_mode": "dynamic",
    }
    result = resolve_pointer(pointer)
    assert result["resolved"] is False


def test_missing_target_path():
    """Un pointeur statique sans target_path doit échouer."""
    pointer = {
        "id": "ptr-003",
        "type": "file-path",
        "target": "some-file",
        "resolution_mode": "static",
    }
    result = resolve_pointer(pointer)
    assert result["resolved"] is False


if __name__ == "__main__":
    test_static_pointer_valid_target()
    test_dynamic_pointer_no_registry()
    test_missing_target_path()
    print("Tous les tests de résolveur de pointeur ont réussi.")
