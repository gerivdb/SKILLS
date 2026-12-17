#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests bout en bout du gate pointeur via le dispatcher et l'implémenteur.

Ces tests passent par dispatcher_gaps.check_push et
implementer_v2.check_operation (gate intégré). Ils ne contournent pas le
dispatcher en appelant le validateur/résolveur directement.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from tools.anamorphoser import dispatcher_gaps
from tools.implementer import implementer_v2

REPO_ROOT = Path(__file__).resolve().parents[1]
VALID_TARGET = REPO_ROOT / "engines" / "pointeur_validator.py"


def _target_hash() -> str:
    return hashlib.sha256(VALID_TARGET.read_bytes()).hexdigest()


def _write_pointer(tmp_path: Path, name: str, data: dict) -> str:
    p = tmp_path / name
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


def _valid_pointer(target_hash: str) -> dict:
    return {
        "id": "ptr-e2e-valid",
        "type": "document-ref",
        "target": "pointeur_validator.py",
        "target_path": str(VALID_TARGET),
        "resolution_mode": "static",
        "validation_mode": "hash",
        "validation_hash": target_hash,
        "bijective": True,
        "has_parent": True,
        "parent_count": 1,
        "status": "valid",
    }


def test_push_valide_accepte(tmp_path):
    """Un pointeur valide (cible existante, hash OK, bijectif, un parent) est accepté."""
    pointer_file = _write_pointer(tmp_path, "valid.json", _valid_pointer(_target_hash()))
    res = dispatcher_gaps.check_push(branch="feat/e2e-valid", operation="push", actor="kilo", pointer_file=pointer_file)
    assert res["authorized"] is True
    assert res["decision"] == "autorise"
    assert res["payload_hash"] is not None
    assert res["target"] == str(VALID_TARGET)


def test_operation_valide_accepte(tmp_path):
    """Un pointeur valide résolu par l'implémenteur est accepté."""
    pointer_file = _write_pointer(tmp_path, "valid.json", _valid_pointer(_target_hash()))
    res = implementer_v2.check_operation(branch="feat/e2e-valid", operation="deploy", actor="kilo", pointer_file=pointer_file)
    assert res["authorized"] is True
    assert res["decision"] == "autorise"


def test_push_non_bijectif_rejete(tmp_path):
    """Un pointeur non bijectif est rejeté par le gate (pas de défaut permissif)."""
    data = _valid_pointer(_target_hash())
    data["bijective"] = False
    pointer_file = _write_pointer(tmp_path, "non_bijective.json", data)
    res = dispatcher_gaps.check_push(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False
    assert res["decision"] == "refuse"


def test_push_parent_absent_rejete(tmp_path):
    """Un pointeur bijectif sans parent est rejeté par le gate."""
    data = _valid_pointer(_target_hash())
    data["has_parent"] = False
    pointer_file = _write_pointer(tmp_path, "no_parent.json", data)
    res = dispatcher_gaps.check_push(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False
    assert res["decision"] == "refuse"


def test_operation_hash_faux_rejete(tmp_path):
    """Un pointeur dont le hash ne correspond pas à la cible est rejeté."""
    data = _valid_pointer("0" * 64)
    pointer_file = _write_pointer(tmp_path, "bad_hash.json", data)
    res = implementer_v2.check_operation(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False
    assert res["decision"] == "refuse"


def test_operation_cible_absente_rejete(tmp_path):
    """Un pointeur vers une cible absente est rejeté par l'implémenteur."""
    data = _valid_pointer(_target_hash())
    data["target_path"] = str(REPO_ROOT / "n_existe_pas.md")
    pointer_file = _write_pointer(tmp_path, "absent.json", data)
    res = implementer_v2.check_operation(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False
    assert res["decision"] == "refuse"


def test_validateur_absent_rejete(tmp_path, monkeypatch):
    """Validateur absent -> gate fermé (fail-closed), pas de pointeur factice."""
    pointer_file = _write_pointer(tmp_path, "valid.json", _valid_pointer(_target_hash()))
    monkeypatch.setattr(dispatcher_gaps, "POINTER_VALIDATOR", Path("C:\\chemin\\inexistant\\validator.py"))
    res = dispatcher_gaps.check_push(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False


def test_validateur_json_illisible_rejete(tmp_path, monkeypatch):
    """Validateur renvoyant un JSON illisible -> rejeté."""
    pointer_file = _write_pointer(tmp_path, "valid.json", _valid_pointer(_target_hash()))
    bad_validator = tmp_path / "bad_validator.py"
    bad_validator.write_text('print("not json")\n', encoding="utf-8")
    monkeypatch.setattr(dispatcher_gaps, "POINTER_VALIDATOR", bad_validator)
    res = dispatcher_gaps.check_push(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False


def test_validateur_timeout_rejete(tmp_path, monkeypatch):
    """Validateur en timeout -> rejeté (fail-closed)."""
    pointer_file = _write_pointer(tmp_path, "valid.json", _valid_pointer(_target_hash()))
    real_run = subprocess.run

    def fake_run(cmd, *args, **kwargs):
        if len(cmd) > 1 and "pointeur_validator" in str(cmd[1]):
            raise subprocess.TimeoutExpired(cmd, 1)
        return real_run(cmd, *args, **kwargs)

    monkeypatch.setattr(subprocess, "run", fake_run)
    res = dispatcher_gaps.check_push(branch="feat/e2e", pointer_file=pointer_file)
    assert res["authorized"] is False


# --- Codes de sortie des CLI (requirement: 0 accept, 2 reject, 3 erreur interne) ---

def _run_cli(script: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *extra], capture_output=True, text=True)


def test_cli_validator_exit_codes(tmp_path):
    """Validator : exit 0 accept, exit 2 reject, exit 3 lecture impossible."""
    validator = REPO_ROOT / "engines" / "pointeur_validator.py"
    valid_file = _write_pointer(tmp_path, "valid.json", _valid_pointer(_target_hash()))
    invalid_file = _write_pointer(tmp_path, "invalid.json", {"id": "x", "type": "document-ref", "bijective": False})

    ok = _run_cli(validator, valid_file)
    assert ok.returncode == 0

    rej = _run_cli(validator, invalid_file)
    assert rej.returncode == 2

    missing = _run_cli(validator, tmp_path / "n_existe_pas.json")
    assert missing.returncode == 3

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not valid json", encoding="utf-8")  # JSON invalide brut
    illisible = _run_cli(validator, bad_json)
    assert illisible.returncode == 3


def test_cli_resolver_exit_codes(tmp_path):
    """Résolveur : exit 0 résolu, exit 2 non résolu, exit 3 lecture impossible."""
    resolver = REPO_ROOT / "engines" / "pointeur_resolver.py"
    ok_ptr = _write_pointer(tmp_path, "ok.json", {
        "id": "x", "type": "document-ref", "target_path": str(VALID_TARGET),
        "resolution_mode": "static", "validation_mode": "hash", "validation_hash": _target_hash(),
    })
    absent_ptr = _write_pointer(tmp_path, "absent.json", {
        "id": "x", "type": "document-ref", "target_path": str(REPO_ROOT / "n_existe_pas.md"),
        "resolution_mode": "static",
    })

    ok = _run_cli(resolver, ok_ptr)
    assert ok.returncode == 0

    rej = _run_cli(resolver, absent_ptr)
    assert rej.returncode == 2

    missing = _run_cli(resolver, tmp_path / "n_existe_pas.json")
    assert missing.returncode == 3


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
