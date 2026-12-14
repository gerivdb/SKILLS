"""Tests unitaires pour repo-identity-guard."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repo_identity_guard import (
    load_strata_enum,
    normalize_stratum,
    validate_structure,
    validate_file,
    check_local_path,
)

ENUM = load_strata_enum()


def test_valeur_dans_enum():
    assert "L4-TOOLS" in ENUM
    assert "L0-CANON" in ENUM


def test_normalize_alias():
    assert normalize_stratum("L4") == "L4-TOOLS"
    assert normalize_stratum("L0") == "L0-CANON"
    assert normalize_stratum("L4-TOOLS") == "L4-TOOLS"


def test_structure_conforme():
    data = {
        "name": "TEST",
        "strate": "L4-TOOLS",
        "stratum": "L4-TOOLS",
        "version": "1.0.0",
        "status": "active",
        "repo": "gerivdb/TEST",
        "type": "repo",
    }
    errors = validate_structure(data, ENUM, None)
    assert errors == []


def test_structure_stratum_hors_enum():
    data = {
        "name": "TEST",
        "strate": "L4-TOOLS",
        "stratum": "L999",
        "version": "1.0.0",
        "status": "active",
        "repo": "gerivdb/TEST",
        "type": "repo",
    }
    errors = validate_structure(data, ENUM, None)
    assert any("stratum" in e and "hors enum" in e for e in errors)


def test_structure_repo_dict():
    data = {
        "name": "TEST",
        "strate": "L4-TOOLS",
        "stratum": "L4-TOOLS",
        "version": "1.0.0",
        "status": "active",
        "repo": {"name": "TEST"},
        "type": "repo",
    }
    errors = validate_structure(data, ENUM, None)
    assert any("repo" in e and "string" in e for e in errors)


def test_structure_status_invalide():
    data = {
        "name": "TEST",
        "strate": "L4-TOOLS",
        "stratum": "L4-TOOLS",
        "version": "1.0.0",
        "status": "ACTIF",
        "repo": "gerivdb/TEST",
        "type": "repo",
    }
    errors = validate_structure(data, ENUM, None)
    assert any("status" in e for e in errors)


def test_validate_file_conforme(tmp_path):
    f = tmp_path / "REPO.yaml"
    f.write_text(
            "name: TEST\n"
            "strate: L4-TOOLS\n"
            "stratum: L4-TOOLS\n"
            'version: "1.0.0"\n'
            "status: active\n"
            "repo: gerivdb/TEST\n"
            "type: repo\n",
            encoding="utf-8",
        )
    errors = validate_file(f, ENUM, None)
    assert errors == []


def test_validate_file_repo_dict(tmp_path):
    f = tmp_path / "REPO.yaml"
    f.write_text(
        "name: TEST\n"
        "stratum: L4-TOOLS\n"
        'version: "1.0.0"\n'
        "status: active\n"
        "repo: {name: TEST}\n"
        "type: repo\n",
        encoding="utf-8",
    )
    errors = validate_file(f, ENUM, None)
    assert any("repo" in e for e in errors)


def test_check_sans_fichier(tmp_path):
    errors = check_local_path(str(tmp_path), ENUM, None)
    assert len(errors) > 0
    assert "aucun fichier d'identité" in errors[0]


if __name__ == "__main__":
    import tempfile
    tmp_path = Path(tempfile.mkdtemp())
    test_valeur_dans_enum()
    test_normalize_alias()
    test_structure_conforme()
    test_structure_stratum_hors_enum()
    test_structure_repo_dict()
    test_structure_status_invalide()
    test_validate_file_conforme(tmp_path)
    test_validate_file_repo_dict(tmp_path)
    test_check_sans_fichier(tmp_path)
    print("Tous les tests unitaires repo-identity-guard passent")
