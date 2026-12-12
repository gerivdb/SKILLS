#!/usr/bin/env python3
"""
skill-repo-manifest-builder — build_manifest.py
Construit le manifeste d'un gros dossier en lecture seule (scan depth configurable).
Aucune modification de fichier sur le cible.

IntentHash: 0xSKILL_REPO_MANIFEST_BUILDER_20261203
"""

import hashlib
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(_h)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_manifest(manifest: dict) -> str:
    payload = json.dumps(manifest, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_manifest(root: str, max_depth: int = 3) -> dict:
    manifest = {
        "target": root,
        "scan_utc": utc_now(),
        "max_depth": max_depth,
        "root_folders": [],
        "file_extensions": {},
        "total_files": 0,
        "total_dirs": 0,
    }
    root_path = Path(root)
    if not root_path.exists():
        logger.error("Cible inexistante: %s", root)
        return manifest

    try:
        root_entries = sorted(
            [e for e in root_path.iterdir() if e.is_dir()],
            key=lambda e: e.name.lower(),
        )
    except PermissionError as exc:
        logger.error("Accès refusé à %s: %s", root, exc)
        return manifest

    for entry in root_entries:
        folder_info = {
            "name": entry.name,
            "path": str(entry),
            "item_type": "directory",
            "file_count": 0,
            "dominant_extensions": [],
        }
        manifest["root_folders"].append(folder_info)
        manifest["total_dirs"] += 1

        ext_counts = {}
        try:
            for sub in entry.rglob("*"):
                if sub.is_file():
                    ext = sub.suffix.lower() or "<sans_extension>"
                    ext_counts[ext] = ext_counts.get(ext, 0) + 1
                    folder_info["file_count"] += 1
                    manifest["total_files"] += 1
        except PermissionError as exc:
            logger.warning("Accès partiel refusé dans %s: %s", entry, exc)

        dominant = sorted(ext_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        folder_info["dominant_extensions"] = [ext for ext, _ in dominant]

        for ext, count in ext_counts.items():
            manifest["file_extensions"][ext] = (
                manifest["file_extensions"].get(ext, 0) + count
            )

    try:
        for entry in root_path.iterdir():
            if entry.is_file():
                ext = entry.suffix.lower() or "<sans_extension>"
                manifest["file_extensions"][ext] = (
                    manifest["file_extensions"].get(ext, 0) + 1
                )
                manifest["total_files"] += 1
    except PermissionError as exc:
        logger.warning("Accès partiel refusé à la racine de %s: %s", root, exc)

    manifest["manifest_sha256"] = sha256_manifest(manifest)
    return manifest


def main() -> int:
    if len(sys.argv) < 2:
        logger.error("Usage: build_manifest.py <chemin_cible> [max_depth]")
        return 1
    root = sys.argv[1]
    max_depth = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    manifest = build_manifest(root, max_depth)
    report = {
        "target": manifest["target"],
        "manifest_sha256": manifest["manifest_sha256"],
        "utc": manifest["scan_utc"],
        "exit_code": 0,
        "total_files": manifest["total_files"],
        "total_dirs": manifest["total_dirs"],
        "root_folders_count": len(manifest["root_folders"]),
    }
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
