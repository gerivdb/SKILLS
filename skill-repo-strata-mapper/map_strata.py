#!/usr/bin/env python3
"""
skill-repo-strata-mapper — map_strata.py
Assigne chaque entité d'un gros dossier à une strate canonique selon unified-design.
Principe P-03 : stratum obligatoire.

IntentHash: 0xSKILL_REPO_STRATA_MAPPER_20261203
"""

import json
import logging
import os
import sys
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(_h)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Mapping de strates par contenu dominant (défini dans citizen-strata-assigner)
STRATA_MAPPING = {
    "schemas": "L0-CANON",
    "REGISTERS": "L0-CANON",
    "ONTOLOGY": "L0-CANON",
    "GOVERNANCE-HUB": "L0-CANON",
    "scripts": "L1-INFRA",
    "bin": "L1-INFRA",
    "tooling": "L1-INFRA",
    "ci": "L1-INFRA",
    "bus": "L2-PLATFORM",
    "automation": "L2-PLATFORM",
    "monitoring": "L2-PLATFORM",
    "metrics": "L2-PLATFORM",
    "agents": "L3-CITIZENS",
    "citizens": "L3-CITIZENS",
    "tools": "L4-TOOLS",
    "src": "L4-TOOLS",
    "packages": "L4-TOOLS",
    ".archive": "Archives",
    "backups": "Archives",
    "restored-*": "Archives",
    "tmp": "Archives",
    "__pycache__": "Cache",
    ".cache": "Cache",
    ".benchmarks": "Cache",
    ".pytest_cache": "Cache",
    ".ruff_cache": "Cache",
    ".rustup": "Cache",
    "node_modules": "Cache",
}

ARCHIVE_PREFIXES = (".archive", "backups", "restored-", "tmp")
CACHE_NAMES = ("__pycache__", ".cache", ".benchmarks", ".pytest_cache", ".ruff_cache", ".rustup", "node_modules")


def assign_stratum(folder_name: str) -> str:
    """Assigne une strate selon le nom du dossier."""
    if folder_name in STRATA_MAPPING:
        return STRATA_MAPPING[folder_name]
    if folder_name.startswith(ARCHIVE_PREFIXES):
        return "Archives"
    if folder_name in CACHE_NAMES:
        return "Cache"
    if folder_name.startswith("."):
        return "Cache"
    return "L4-TOOLS"  # défaut pour dossiers outils non classifiés


def main() -> int:
    if len(sys.argv) < 2:
        logger.error("Usage: map_strata.py <dossier_racine> [sous_dossier1] [sous_dossier2] ...")
        return 1
    folders = sys.argv[1:]
    assignments = []
    for folder in folders:
        name = os.path.basename(folder.rstrip(os.sep))
        stratum = assign_stratum(name)
        assignments.append({
            "folder": folder,
            "name": name,
            "stratum": stratum,
            "utc": utc_now(),
        })
        logger.info("%s -> stratum %s", name, stratum)
    print(json.dumps({
        "assignments": assignments,
        "utc": utc_now(),
        "exit_code": 0,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
