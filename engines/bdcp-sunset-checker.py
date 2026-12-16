#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bdcp-sunset-checker.py — Vérification du cycle de vie des ADR BDCP.

Vérifie que `review_date` n'est pas dépassée sur tous les ADR BDCP dans
GOVERNANCE-HUB/ADR/. Signale les ADR expirés qui nécessitent une réactivation
manuelle ou une mise à jour de leur date de révision.

Utilisé pour appliquer la politique sunset (ADR-BDCP-SUNSET-20261217.md).
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ADR_DIR = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR")

BDCP_ADR_PATTERN = re.compile(r"^ADR-BDCP-.*\.md$")


def _parse_frontmatter(content: str) -> dict[str, Any]:
    """Extrait le frontmatter YAML d'un fichier ADR."""
    if not content.startswith("---\n"):
        return {}
    end = content.find("\n---\n", 4)
    if end == -1:
        return {}
    fm_text = content[4:end]
    fm: dict[str, Any] = {}
    for line in fm_text.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fm[key.strip()] = value.strip().strip('"')
    return fm


def _is_expired(review_date_str: str | None) -> tuple[bool, str | None]:
    """Vérifie si une date de révision est dépassée."""
    if not review_date_str:
        return False, None
    try:
        review_date = datetime.strptime(review_date_str, "%Y-%m-%d").date()
    except ValueError:
        return False, None
    today = date.today()
    return review_date < today, review_date_str


def check_all_adr() -> list[dict[str, Any]]:
    """Vérifie tous les ADR BDCP et retourne ceux expirés ou sans date de révision."""
    results: list[dict[str, Any]] = []
    if not ADR_DIR.exists():
        print(f"Répertoire ADR introuvable: {ADR_DIR}")
        return results

    for adr_file in sorted(ADR_DIR.iterdir()):
        if not BDCP_ADR_PATTERN.match(adr_file.name):
            continue
        content = adr_file.read_text(encoding="utf-8")
        fm = _parse_frontmatter(content)
        status = fm.get("status", "inconnu")
        review_date = fm.get("review_date")
        intent_hash = fm.get("intent_hash", "")

        expired, review_date_str = _is_expired(review_date)

        results.append(
            {
                "file": adr_file.name,
                "status": status,
                "intent_hash": intent_hash,
                "review_date": review_date_str,
                "expired": expired,
            }
        )

    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BDCP sunset checker")
    parser.add_argument("--fix", action="store_true", help="Ne fait que lister (pas de modification)")
    args = parser.parse_args()

    results = check_all_adr()
    expired = [r for r in results if r["expired"]]

    print(f"ADR BDCP vérifiés: {len(results)}")
    print(f"ADR expirés: {len(expired)}")

    for r in results:
        flag = " EXPIRÉ" if r["expired"] else " OK"
        print(f"  [{r['status']:10}] {r['file']:50} review_date={r['review_date']} {flag}")

    if expired:
        print("\nADR expirés nécessitant une réactivation ou mise à jour de review_date:")
        for r in expired:
            print(f"  - {r['file']} (review_date={r['review_date']})")
        sys.exit(1)
    else:
        print("\nTous les ADR BDCP sont à jour.")
        sys.exit(0)
