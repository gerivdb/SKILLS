#!/usr/bin/env python3
"""
validate_manifest.py — Validation d'un manifeste Chrome MV3 avant chargement.

Détecte :
- Clés non standards (commençant par '_' ou non dans la liste blanche MV3)
- Dossiers réservés/interdits (__pycache__, .git, node_modules, .vscode)
- Clés obligatoires manquantes (manifest_version, name, version)

Contraintes :
- Lecture seule, pas de boucle, timeout 30s
- Hash SHA-256 côté Python (hashlib), jamais par le LLM
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def fail(msg, code=1):
    print("ERREUR [%s] %s" % (now_utc(), msg))
    sys.exit(code)


# Clés officielles du manifeste Chrome MV3 (liste blanche)
MV3_ALLOWED_KEYS = {
    "manifest_version", "name", "version", "version_name", "description",
    "default_locale", "icons", "permissions", "optional_permissions",
    "host_permissions", "content_scripts", "web_accessible_resources",
    "background", "action", "side_panel", "sidebar_action",
    "declarative_net_request", "externally_connectable",
    "content_security_policy", "sandbox", "storage",
    "minimum_chrome_version", "platforms", "requirements",
    "sockets", "file_handlers", "file_system_provider_capabilities",
    "printing", "printing.metrics", "usb", "serial", "bluetooth",
    "system.storage", "system.cpu", "system.memory", "system.display",
    "system.network", "system.log", "system.proxy",
    "commands", "omnibox", "keyboard_shortcuts",
    "chrome_url_overrides", "incognito", "sandboxed_page",
    "devtools_page", "automation", "extension_pages",
    "update_url", "homepage_url", "short_name",
    "offline_enabled", "options_ui", "file_browser_handlers",
    "import", "export", "file_system_provider",
    "media_galleries", "tabCapture", "enterprise.deviceAttributes",
    "enterprise.platformKeys", "enterprise.networkingAttributes",
    "enterprise.remoteAttributes", "enterprise.serial",
    "experiments", "nacl_modules", "nacl_module_path",
}

REQUIRED_KEYS = {"manifest_version", "name", "version"}

RESERVED_DIRS = {"__pycache__", ".git", "node_modules", ".vscode"}

RESERVED_PREFIXES = ("_",)


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def validate_manifest(manifest_path, ext_path):
    """Valide le manifeste et scanne le répertoire."""
    errors = []
    warnings = []

    # 1. Lire et parser le manifest
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as e:
        fail("Impossible de parser le manifest.json : %s" % str(e))

    # 2. Vérifier les clés non standards
    invalid_keys = []
    for key in manifest.keys():
        if key not in MV3_ALLOWED_KEYS:
            invalid_keys.append(key)
    if invalid_keys:
        errors.append("Clés non standards détectées : " + ", ".join(sorted(invalid_keys)))

    # 3. Vérifier les clés obligatoires manquantes
    missing = REQUIRED_KEYS - set(manifest.keys())
    if missing:
        errors.append("Clés obligatoires manquantes : " + ", ".join(sorted(missing)))

    # 4. Scanner le répertoire pour les dossiers réservés
    reserved_found = []
    if ext_path is not None:
        ext_path = Path(ext_path)
        try:
            for entry in ext_path.iterdir():
                if entry.is_dir() and entry.name in RESERVED_DIRS:
                    reserved_found.append(entry.name)
                elif entry.is_dir() and entry.name.startswith(RESERVED_PREFIXES):
                    reserved_found.append(entry.name)
        except Exception:
            pass
    if reserved_found:
        errors.append("Dossiers réservés/interdits détectés : " + ", ".join(sorted(reserved_found)))

    manifest_valid = len(errors) == 0

    return {
        "manifest_valid": manifest_valid,
        "invalid_keys": sorted(invalid_keys),
        "reserved_dirs": sorted(reserved_found),
        "missing_required": sorted(missing),
        "error_count": len(errors),
        "warnings": warnings,
        "errors": errors,
        "manifest_version": manifest.get("manifest_version"),
        "extension_name": manifest.get("name"),
        "extension_version": manifest.get("version"),
    }


def write_yaml(obj, path):
    lines = []
    lines.append("utc_extraction: '%s'" % obj["utc_extraction"])
    lines.append("skill: '%s'" % obj["skill"])
    lines.append("intent_hash: '%s'" % obj["intent_hash"])
    lines.append("extension_path: '%s'" % obj["extension_path"])
    lines.append("manifest_valid: %s" % ("true" if obj["manifest_valid"] else "false"))
    lines.append("invalid_keys: '%s'" % ",".join(obj["invalid_keys"]))
    lines.append("reserved_dirs: '%s'" % ",".join(obj["reserved_dirs"]))
    lines.append("missing_required: '%s'" % ",".join(obj["missing_required"]))
    lines.append("error_count: %d" % obj["error_count"])
    lines.append("hash_sha256: '%s'" % obj["hash_sha256"])
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Valide un manifeste Chrome MV3 avant chargement (lecture seule)"
    )
    parser.add_argument("--extension-path", required=True, help="Chemin du répertoire d'extension")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    args = parser.parse_args()

    ext_path = Path(args.extension_path)
    manifest_path = ext_path / "manifest.json"

    if not manifest_path.exists():
        fail("manifest.json introuvable dans %s" % ext_path)

    result = validate_manifest(manifest_path, ext_path)

    utc = now_utc()
    result["hash_sha256"] = compute_hash(result)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-manifest-validator",
        "intent_hash": "0xSKILL_CDP_MANIFEST_VALIDATOR_20261201",
        "extension_path": str(ext_path),
        "report_id": "val_" + str(hash(utc))[:8],
    }
    out.update(result)

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    print("[%s] Validation de manifeste terminée" % utc)
    print("  extension: %s" % ext_path)
    print("  manifest_valid: %s" % result["manifest_valid"])
    print("  invalid_keys: %s" % result["invalid_keys"])
    print("  reserved_dirs: %s" % result["reserved_dirs"])
    print("  missing_required: %s" % result["missing_required"])
    print("  error_count: %d" % result["error_count"])
    print("  hash_sha256: %s" % result["hash_sha256"])
    print("  sortie: %s" % args.output)

    return 0 if result["manifest_valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
