#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-orphan-detector.py — Détection des pointeurs orphelins.

Scanne un ensemble de fichiers ou un répertoire pour identifier les pointeurs
dont la cible n'existe pas plus (pointeurs orphelins).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def detect_orphan_pointers(directory: Path) -> list[dict[str, Any]]:
    """Détecte les pointeurs orphelins dans un répertoire.

    Args:
        directory: répertoire à scanner

    Returns:
        liste des pointeurs orphelins avec leur chemin de fichier
    """
    orphans: list[dict[str, Any]] = []

    if not directory.exists():
        return orphans

    for file_path in directory.rglob("*.md"):
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception:
            continue

        # Extraire les pointeurs YAML intégrés
        import re

        pointer_blocks = re.findall(
            r"pointer:\s*\n((?:\s+[^\n]+\n?)+)", content
        )

        for block in pointer_blocks:
            try:
                import yaml

                pointer_data = yaml.safe_load(block)
                if isinstance(pointer_data, dict) and "pointer" in pointer_data:
                    pointer = pointer_data["pointer"]
                    target_path = pointer.get("target_path", "")
                    target_repo = pointer.get("target_repo", "")

                    if target_repo and target_path:
                        full_path = Path(target_repo) / target_path
                    elif target_path:
                        full_path = Path(target_path)
                    else:
                        continue

                    if not full_path.exists():
                        orphans.append(
                            {
                                "pointer_id": pointer.get("id", "inconnu"),
                                "target": pointer.get("target", ""),
                                "target_path": str(full_path),
                                "file": str(file_path),
                            }
                        )
            except Exception:
                continue

    return orphans


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) > 1:
        directory = Path(sys.argv[1])
    else:
        directory = Path(".")

    orphans = detect_orphan_pointers(directory)
    print(json.dumps(orphans, ensure_ascii=False, indent=2))
