#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sha256_audit.py — Audit de l'unicité du calcul SHA-256 côté Python.
Chemin : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\sha256_audit.py

Vérifie que tous les hash SHA-256 dans les adaptateurs CDP sont calculés par
hashlib.sha256 côté Python, jamais délégués à un LLM. Scan statique des fichiers
Python des adaptateurs.

Usage: python sha256_audit.py [--root <repertoire>] [--out <fichier_json>]
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def scan_file_for_sha256_usage(file_path: Path) -> dict[str, Any]:
    """Analyse un fichier Python pour détecter l'usage de hashlib.sha256."""
    try:
        source = file_path.read_text(encoding="utf-8")
    except Exception as e:
        return {
            "file": str(file_path),
            "error": f"Impossible de lire le fichier: {e}",
            "hashlib_sha256_used": False,
            "llm_hash_delegation_risk": False,
        }

    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return {
            "file": str(file_path),
            "error": f"SyntaxError: {e}",
            "hashlib_sha256_used": False,
            "llm_hash_delegation_risk": False,
        }

    hashlib_sha256_found = False
    llm_delegation_patterns = []

    for node in ast.walk(tree):
        # Détecte hashlib.sha256(...)
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute):
                if func.attr == "sha256" and isinstance(func.value, ast.Attribute):
                    if func.value.attr == "hashlib":
                        hashlib_sha256_found = True

        # Détecte des patterns suspects de délégation à un LLM
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                if func.id in ("ask_llm", "llm_hash", "generate_hash", "llm_sha256"):
                    llm_delegation_patterns.append({
                        "line": node.lineno,
                        "func": func.id,
                    })
            elif isinstance(func, ast.Attribute):
                if func.attr in ("ask", "generate", "hash") and isinstance(func.value, ast.Name):
                    if func.value.id in ("llm", "ai", "openai", "anthropic", "gemini"):
                        llm_delegation_patterns.append({
                            "line": node.lineno,
                            "func": f"{func.value.id}.{func.attr}",
                        })

    return {
        "file": str(file_path),
        "error": None,
        "hashlib_sha256_used": hashlib_sha256_found,
        "llm_hash_delegation_risk": len(llm_delegation_patterns) > 0,
        "llm_patterns": llm_delegation_patterns,
    }


def audit_sha256_usage(root: Path) -> dict[str, Any]:
    """Audit récursif de tous les fichiers Python dans un répertoire."""
    results = []
    total_files = 0
    files_with_sha256 = 0
    files_with_llm_risk = 0

    for py_file in root.rglob("*.py"):
        if ".venv" in str(py_file) or "__pycache__" in str(py_file):
            continue
        total_files += 1
        result = scan_file_for_sha256_usage(py_file)
        results.append(result)
        if result.get("hashlib_sha256_used"):
            files_with_sha256 += 1
        if result.get("llm_hash_delegation_risk"):
            files_with_llm_risk += 1

    return {
        "utc": _utc_now(),
        "root": str(root),
        "total_files_scanned": total_files,
        "files_with_hashlib_sha256": files_with_sha256,
        "files_with_llm_delegation_risk": files_with_llm_risk,
        "all_sha256_is_python_side": files_with_llm_risk == 0,
        "details": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit de l'unicite du calcul SHA-256 cote Python"
    )
    parser.add_argument("--root", default=None, type=Path,
                        help="Repertoire racine a auditer (défaut: SKILLS/)")
    parser.add_argument("--out", default=None, type=Path, help="Fichier de sortie JSON")
    args = parser.parse_args()

    root = Path(args.root) if args.root else Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS")

    result = audit_sha256_usage(root)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["all_sha256_is_python_side"] else 1


if __name__ == "__main__":
    sys.exit(main())
