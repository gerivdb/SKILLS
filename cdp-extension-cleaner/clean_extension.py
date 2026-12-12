#!/usr/bin/env python3
"""
clean_extension.py — Nettoie un répertoire d'extension Chrome avant chargement.

Supprime :
- Dossiers : __pycache__, .git, node_modules, .vscode
- Fichiers/dossiers commençant par '_' (réservés par Chrome)

Contraintes :
- Lecture + suppression uniquement, timeout 30s
- Hash SHA-256 côté Python (hashlib), jamais par le LLM
"""

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def fail(msg, code=1):
    print("ERREUR [%s] %s" % (now_utc(), msg))
    sys.exit(code)


RESERVED_DIRS = {"__pycache__", ".git", "node_modules", ".vscode"}
RESERVED_PREFIXES = ("_",)


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def clean_extension(ext_path, quarantine_dir=None):
    """Nettoie le répertoire d'extension."""
    ext_path = Path(ext_path)
    if not ext_path.exists():
        fail("Répertoire introuvable : %s" % ext_path)

    files_removed = []
    dirs_removed = []
    errors = []

    # Créer le répertoire de quarantaine si nécessaire
    if quarantine_dir:
        q_path = Path(quarantine_dir)
        q_path.mkdir(parents=True, exist_ok=True)

    # Parcourir tous les éléments (racine et récursif pour les dossiers réservés connus)
    all_entries = list(ext_path.rglob("*"))
    # Trier pour traiter les dossiers profonds en premier
    all_entries.sort(key=lambda p: len(p.parts), reverse=True)

    for entry in all_entries:
        name = entry.name
        should_remove = False

        if entry.is_dir():
            if name in RESERVED_DIRS or name.startswith(RESERVED_PREFIXES):
                should_remove = True
        else:
            if name.startswith(RESERVED_PREFIXES):
                should_remove = True

        if should_remove:
            try:
                if quarantine_dir:
                    dest = q_path / entry.relative_to(ext_path)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(entry), str(dest))
                else:
                    if entry.is_dir():
                        shutil.rmtree(str(entry))
                    else:
                        entry.unlink()
                if entry.is_dir():
                    dirs_removed.append(str(entry.relative_to(ext_path)))
                else:
                    files_removed.append(str(entry.relative_to(ext_path)))
            except Exception as e:
                errors.append("%s : %s" % (entry.relative_to(ext_path), str(e)))

    status = "cleaned" if not errors else ("partial" if (files_removed or dirs_removed) else "error")

    return {
        "files_removed": sorted(files_removed),
        "dirs_removed": sorted(dirs_removed),
        "quarantine_dir": str(quarantine_dir) if quarantine_dir else "",
        "status": status,
        "error_count": len(errors),
        "errors": errors,
    }


def write_yaml(obj, path):
    lines = []
    lines.append("utc_extraction: '%s'" % obj["utc_extraction"])
    lines.append("skill: '%s'" % obj["skill"])
    lines.append("intent_hash: '%s'" % obj["intent_hash"])
    lines.append("extension_path: '%s'" % obj["extension_path"])
    lines.append("files_removed: '%s'" % ",".join(obj["files_removed"]))
    lines.append("dirs_removed: '%s'" % ",".join(obj["dirs_removed"]))
    lines.append("quarantine_dir: '%s'" % obj["quarantine_dir"])
    lines.append("status: '%s'" % obj["status"])
    lines.append("hash_sha256: '%s'" % obj["hash_sha256"])
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Nettoie un répertoire d'extension Chrome avant chargement (lecture + suppression)"
    )
    parser.add_argument("--extension-path", required=True, help="Chemin du répertoire d'extension")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    parser.add_argument("--quarantine-dir", help="Répertoire de quarantaine (optionnel)")
    args = parser.parse_args()

    ext_path = Path(args.extension_path)
    if not ext_path.exists():
        fail("Répertoire introuvable : %s" % ext_path)

    result = clean_extension(ext_path, args.quarantine_dir)

    utc = now_utc()
    result["hash_sha256"] = compute_hash(result)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-extension-cleaner",
        "intent_hash": "0xSKILL_CDP_EXTENSION_CLEANER_20261201",
        "extension_path": str(ext_path),
        "log_id": "clean_" + str(hash(utc))[:8],
    }
    out.update(result)

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    print("[%s] Nettoyage d'extension terminé" % utc)
    print("  extension: %s" % ext_path)
    print("  fichiers supprimes: %d" % len(result["files_removed"]))
    print("  dossiers supprimes: %d" % len(result["dirs_removed"]))
    print("  statut: %s" % result["status"])
    print("  hash_sha256: %s" % result["hash_sha256"])
    print("  sortie: %s" % args.output)

    return 0 if result["status"] in ("cleaned", "partial") else 1


if __name__ == "__main__":
    sys.exit(main())
