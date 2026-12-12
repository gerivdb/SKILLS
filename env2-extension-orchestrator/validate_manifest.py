#!/usr/bin/env python3
"""
validate_manifest.py — Validation MV3 des manifests d'extension Chromium.
Utilisé par le skill env2-extension-orchestrator avant toute tentative de déploiement.
"""
import json
import sys
import os
from pathlib import Path

REQUIRED_FIELDS = ["manifest_version", "name", "version"]
OPTIONAL_BUT_EXPECTED = ["action", "content_scripts", "host_permissions", "permissions"]


def load_manifest(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate(manifest: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []

    # Vérifier manifest_version
    if manifest.get("manifest_version") != 3:
        errors.append("manifest_version doit être égal à 3 (MV3 requis)")

    # Vérifier les champs obligatoires
    for field in REQUIRED_FIELDS:
        if field not in manifest:
            errors.append(f"Champ obligatoire manquant : {field}")
        elif not manifest[field]:
            errors.append(f"Champ obligatoire vide : {field}")

    # Vérifier au moins un point d'entrée (action ou browser_action)
    if "action" not in manifest and "browser_action" not in manifest:
        errors.append("Aucun point d'entrée : 'action' ou 'browser_action' manquant")

    # Vérifier content_scripts (recommandé pour M3)
    if "content_scripts" not in manifest:
        errors.append("Champ recommandé manquant : content_scripts (requis pour les extensions M3)")

    # Vérifier que name et version sont des strings non vides
    if "name" in manifest and not isinstance(manifest["name"], str):
        errors.append("'name' doit être une chaîne de caractères")
    if "version" in manifest and not isinstance(manifest["version"], str):
        errors.append("'version' doit être une chaîne de caractères")

    return len(errors) == 0, errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python validate_manifest.py <chemin/vers/manifest.json>")
        return 2

    manifest_path = Path(sys.argv[1])
    if not manifest_path.exists():
        print(json.dumps({"error": f"Fichier introuvable : {manifest_path}"}))
        return 1

    try:
        manifest = load_manifest(str(manifest_path))
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"JSON invalide : {e}"}))
        return 1

    ok, errors = validate(manifest)
    if ok:
        result = {"status": "OK", "manifest": str(manifest_path), "manifest_version": manifest.get("manifest_version")}
        print(json.dumps(result, ensure_ascii=False))
        return 0
    else:
        result = {
            "status": "ERROR",
            "manifest": str(manifest_path),
            "errors": errors,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
