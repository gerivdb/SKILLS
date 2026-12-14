#!/usr/bin/env python3
"""
reparer-multi-document-yaml.py — Répare les fichiers d'identité contenant
plusieurs documents YAML séparés par '---' (yaml.safe_load échoue avec
'expected a single document').

Fusionne tous les documents en un seul, en gardant la première occurrence
de chaque clé, puis ajoute les clés requises manquantes du schéma strict.

Usage :
    python reparer-multi-document-yaml.py <fichier1> [fichier2 ...]
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError as exc:
    print(f"[reparer-multi-document-yaml] FATAL: module yaml indisponible : {exc}", file=sys.stderr)
    sys.exit(2)

REQUIRED_KEYS = ("strate", "stratum", "version", "status", "repo", "name", "type")
DEFAULT_VERSION = "1.0.0"
DEFAULT_STATUS = "active"
DEFAULT_TYPE = "repo"


def split_documents(text: str) -> list[str]:
    """Sépare le texte en documents YAML d'après les séparateurs '---'."""
    lines = text.splitlines()
    docs: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        if line.strip() == "---":
            if current or docs:
                docs.append(current)
                current = []
        else:
            current.append(line)
    if current:
        docs.append(current)
    return ["\n".join(d) for d in docs if any(l.strip() for l in d)]


def parse_document(text: str) -> dict:
    """Parse un document YAML en dict (ou dict vide si vide/invalide)."""
    text = text.strip()
    if not text:
        return {}
    data = yaml.safe_load(text)
    if data is None:
        return {}
    if not isinstance(data, dict):
        return {}
    return data


def merge_documents(docs: list[dict]) -> dict:
    """Fusionne plusieurs dicts, première occurrence de chaque clé gagne."""
    merged: dict = {}
    for d in docs:
        for k, v in d.items():
            if k not in merged:
                merged[k] = v
    return merged


def derive_missing(merged: dict) -> dict:
    """Déduit les valeurs par défaut pour les clés requises manquantes."""
    missing: dict = {}
    name = merged.get("name") or ""
    repo = merged.get("repo") or ""
    stratum = merged.get("stratum") or merged.get("strate") or ""
    status = merged.get("status") or DEFAULT_STATUS
    entity_type = merged.get("type") or DEFAULT_TYPE

    if "name" not in merged:
        missing["name"] = name
    if "strate" not in merged:
        missing["strate"] = stratum
    if "stratum" not in merged:
        missing["stratum"] = stratum
    if "version" not in merged:
        missing["version"] = DEFAULT_VERSION
    if "status" not in merged:
        missing["status"] = status
    if "repo" not in merged:
        missing["repo"] = repo
    if "type" not in merged:
        missing["type"] = entity_type
    return missing


def dict_to_yaml_lines(data: dict) -> str:
    """Convertit un dict en YAML valide via yaml.safe_dump."""
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, default_flow_style=False)


def repair_file(path: Path) -> bool:
    """Répare un fichier multi-document YAML. Retourne True si modifié."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"[reparer-multi-document-yaml] ERREUR lecture {path}: {exc}", file=sys.stderr)
        return False

    docs_text = split_documents(text)
    docs = [parse_document(d) for d in docs_text]
    merged = merge_documents(docs)
    missing = derive_missing(merged)

    if not missing and len(docs) <= 1:
        return False  # déjà bon

    # Construire le nouveau contenu : un seul document YAML avec toutes les clés
    full = dict(merged)
    full.update(missing)
    new_text = dict_to_yaml_lines(full)

    try:
        path.write_text(new_text, encoding="utf-8")
    except OSError as exc:
        print(f"[reparer-multi-document-yaml] ERREUR écriture {path}: {exc}", file=sys.stderr)
        return False

    print(f"[REPARÉ] {path}: {len(docs)} documents fusionnés, +{list(missing.keys())}")
    return True


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python reparer-multi-document-yaml.py <fichier1> [fichier2 ...]", file=sys.stderr)
        return 2
    repaired = 0
    for arg in sys.argv[1:]:
        p = Path(arg)
        if repair_file(p):
            repaired += 1
    print(f"\n[reparer-multi-document-yaml] {repaired} fichier(s) réparé(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
