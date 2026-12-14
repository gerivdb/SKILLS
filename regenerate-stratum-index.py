#!/usr/bin/env python3
"""Régénère stratum-index.json depuis known_repositories.yaml + sous-manifests sot/.

Lit chaque sous-manifest, extrait la liste des dépôts, scanne chaque local_path
sur disque pour détecter les clés canoniques (strate, stratum, version) en racine
du fichier d'identité (.repo-identity.yaml ou REPO.yaml), et écrit un nouvel
index JSON compatible avec strate-guard.py.

Usage:
    python regenerate-stratum-index.py [--dry-run]
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

GOV = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")
KNOWN_REPOS = GOV / "known_repositories.yaml"
SOT_DIR = GOV / "sot"
INDEX_OUT = SOT_DIR / "stratum-index.json"

IDENTITY_NAMES = (".repo-identity.yaml", "REPO.yaml")


def load_known_repos() -> dict:
    with KNOWN_REPOS.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_submanifest(submanifest_path: Path) -> list[dict]:
    with submanifest_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("repos", [])


def read_yaml_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def has_root_keys(text: str) -> tuple[bool, bool, bool]:
    """Détecte strate, stratum, version en racine (indentation 0, pas de commentaire)."""
    lines = text.splitlines()
    has_strate = False
    has_stratum = False
    has_version = False
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t"):
            continue
        if stripped.startswith("strate:") or stripped.startswith("strate :"):
            has_strate = True
        if stripped.startswith("stratum:") or stripped.startswith("stratum :"):
            has_stratum = True
        if stripped.startswith("version:") or stripped.startswith("version :"):
            has_version = True
    return has_strate, has_stratum, has_version


def find_identity_file(local_path: str, fichier_identite: str | None) -> Path | None:
    p = Path(local_path)
    if fichier_identite:
        cand = p / fichier_identite
        if cand.is_file():
            return cand
    for name in IDENTITY_NAMES:
        cand = p / name
        if cand.is_file():
            return cand
    return None


def build_entry(repo: dict) -> dict:
    name = repo.get("name", "")
    full_repo = repo.get("repo", "")
    local_path = repo.get("local_path", "")
    strate = repo.get("strate")
    stratum = repo.get("stratum")
    status = repo.get("status")
    entity_type = repo.get("entity_type")
    source_file = repo.get("source_file")
    fichier_identite = repo.get("fichier_identite")

    entry = {
        "name": name,
        "repo": full_repo,
        "local_path": local_path,
        "strate": strate,
        "stratum": stratum,
        "version": None,
        "status": status,
        "entity_type": entity_type,
        "source_file": source_file,
        "fichier_identite": fichier_identite,
        "conforme": False,
        "raison": None,
    }

    # Dépôt non présent sur disque
    p = Path(local_path) if local_path else None
    if not p or not p.is_dir():
        entry["conforme"] = True
        entry["raison"] = "depot non actif (dormant)" if status != "active" else "local_path absent du disque"
        return entry

    # Statut non actif
    if status != "active":
        entry["conforme"] = True
        entry["raison"] = f"depot non actif ({status})"
        return entry

    idfile = find_identity_file(local_path, fichier_identite)
    if idfile is None:
        entry["conforme"] = False
        entry["raison"] = "aucun fichier d'identité (.repo-identity.yaml / REPO.yaml)"
        entry["fichier_identite"] = None
        return entry

    entry["fichier_identite"] = idfile.name
    text = read_yaml_text(idfile)
    has_strate, has_stratum, has_version = has_root_keys(text)

    missing = []
    if not has_strate:
        missing.append("strate")
    if not has_stratum:
        missing.append("stratum")
    if not has_version:
        missing.append("version")

    if missing:
        entry["conforme"] = False
        entry["raison"] = "clés manquantes en racine (" + ", ".join(f"{k}=False" for k in missing) + ")"
        # Essayer de lire stratum/version depuis le sous-manifest comme fallback informatif
        entry["stratum"] = stratum
        entry["version"] = None
    else:
        entry["conforme"] = True
        entry["raison"] = None
        # Lire les valeurs réelles depuis le fichier
        for line in text.splitlines():
            stripped = line.strip()
            if line.startswith(" ") or line.startswith("\t"):
                continue
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("stratum:"):
                entry["stratum"] = stripped.split(":", 1)[1].strip().strip('"')
            if stripped.startswith("version:"):
                entry["version"] = stripped.split(":", 1)[1].strip().strip('"')
            if stripped.startswith("strate:"):
                entry["strate"] = stripped.split(":", 1)[1].strip().strip('"')

    return entry


def main() -> int:
    dry_run = "--dry-run" in sys.argv

    data = load_known_repos()
    submanifests = data.get("sub_manifests", [])

    all_repos: list[dict] = []
    total_entry_count = 0
    for sm in submanifests:
        sm_file = GOV / sm.get("file", "")
        if not sm_file.is_file():
            print(f"[WARN] sous-manifest introuvable : {sm_file}", file=sys.stderr)
            continue
        repos = load_submanifest(sm_file)
        for r in repos:
            r["source_file"] = sm.get("file", "")
        all_repos.extend(repos)
        total_entry_count += sm.get("entry_count", 0)

    index_entries = []
    for repo in all_repos:
        entry = build_entry(repo)
        index_entries.append(entry)

    conformes = sum(1 for e in index_entries if e["conforme"])
    non_conformes = len(index_entries) - conformes

    index = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "known_repositories.yaml + sous-manifests sot/ (via scan-identite-depots)",
        "total_depots": len(index_entries),
        "conformes": conformes,
        "non_conformes": non_conformes,
        "index": index_entries,
    }

    if dry_run:
        print(json.dumps(index, indent=2, ensure_ascii=False)[:5000])
        print(f"\n--- DRY RUN --- total={len(index_entries)} conformes={conformes} non_conformes={non_conformes}")
        return 0

    with INDEX_OUT.open("w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"[strate-index] {len(index_entries)} dépôts indexés, {conformes} conformes, {non_conformes} non conformes")
    print(f"[strate-index] écriture : {INDEX_OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
