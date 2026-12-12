#!/usr/bin/env python3
"""
seal_syngrep.py — Wrappe sc_seal_engine.py pour le skill syngrep-seal-orchestrator.
Scelle les artefacts .sc dans un dépôt Git local avec manifeste opposable.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SC_SEAL_ENGINE = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\scripts\engines\sc_seal_engine.py"
)
INTENT_HASH = "0xSKILL_SYNGREP_SEAL_ORCHESTRATOR_20261203"


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Scellement Syngrep .sc (skill syngrep-seal-orchestrator)")
    parser.add_argument("--source", type=str, required=True, help="Fichier JSON source")
    parser.add_argument("--vault-dir", type=str, required=True, help="Dossier vault avec output.sx/.sg/.sc")
    parser.add_argument("--seal-repo", type=str, required=True, help="Dépôt Git de scellement")
    parser.add_argument("--dry-run", action="store_true", help="Mode lecture seule, aucun commit")
    args = parser.parse_args()

    source = Path(args.source)
    vault_dir = Path(args.vault_dir)
    seal_repo = Path(args.seal_repo)

    # Vérifier que sc_seal_engine.py existe
    if not SC_SEAL_ENGINE.exists():
        result = {
            "status": "SEAL_FAIL",
            "error": f"sc_seal_engine.py introuvable: {SC_SEAL_ENGINE}",
            "intent_hash": INTENT_HASH,
            "timestamp_utc": now_utc(),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    # Vérifier l'existence des fichiers
    sx = vault_dir / "output.sx"
    sg = vault_dir / "output.sg"
    sc = vault_dir / "output.sc"

    for p in (source, sx, sg, sc):
        if not p.exists():
            result = {
                "status": "SEAL_FAIL",
                "error": f"Fichier manquant: {p}",
                "intent_hash": INTENT_HASH,
                "timestamp_utc": now_utc(),
            }
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1

    # Calculer les hashes
    hashes = {
        "source_hash": sha256_file(source),
        "sx_hash": sha256_file(sx),
        "sg_hash": sha256_file(sg),
        "sc_hash": sha256_file(sc),
    }

    # Vérifier que output.sc contient les bons sx_hash et sg_hash
    try:
        sc_data = json.loads(sc.read_text(encoding="utf-8"))
        sc_ok = (
            sc_data.get("sx_hash") == hashes["sx_hash"]
            and sc_data.get("sg_hash") == hashes["sg_hash"]
        )
    except Exception:
        sc_ok = False

    if not sc_ok:
        result = {
            "status": "SEAL_FAIL",
            "error": "sc_hash mismatch dans output.sc",
            "hashes": hashes,
            "intent_hash": INTENT_HASH,
            "timestamp_utc": now_utc(),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    sc_hash_16 = hashes["sc_hash"][:16]
    seal_dir = seal_repo / "seals" / source.stem / sc_hash_16

    # Idempotence : skip si déjà scellé
    existing_sc = seal_dir / "output.sc"
    if seal_dir.exists() and existing_sc.exists():
        if sha256_file(existing_sc) == hashes["sc_hash"]:
            result = {
                "status": "SEAL_SKIP",
                "sc_hash": hashes["sc_hash"],
                "seal_dir": str(seal_dir),
                "intent_hash": INTENT_HASH,
                "timestamp_utc": now_utc(),
            }
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

    if args.dry_run:
        result = {
            "status": "SEAL_PASS",
            "source_hash": hashes["source_hash"],
            "sc_hash": hashes["sc_hash"],
            "seal_dir": str(seal_dir),
            "dry_run": True,
            "commit": "",
            "intent_hash": INTENT_HASH,
            "timestamp_utc": now_utc(),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    # Initialiser le seal repo si absent
    if not (seal_repo / ".git").exists():
        subprocess.run(["git", "init"], cwd=str(seal_repo), capture_output=True, check=True)

    # Vérifier l'identité Git
    for key in ("user.name", "user.email"):
        r = subprocess.run(
            ["git", "config", "--get", key],
            cwd=str(seal_repo),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not r.stdout.strip():
            result = {
                "status": "BLOCKER",
                "error": f"Identité Git absente ({key})",
                "intent_hash": INTENT_HASH,
                "timestamp_utc": now_utc(),
            }
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1

    # Copier les fichiers dans le seal repo
    seal_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(sc, seal_dir / "output.sc")

    manifest = {
        "schema_version": 1,
        "source_path": str(source),
        "source_hash": hashes["source_hash"],
        "vault_dir": str(vault_dir),
        "sx_hash": hashes["sx_hash"],
        "sg_hash": hashes["sg_hash"],
        "sc_hash": hashes["sc_hash"],
        "sealed_at_utc": now_utc(),
        "intent_hash": INTENT_HASH,
    }
    manifest_path = seal_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Commit local uniquement
    subprocess.run(["git", "add", "seals"], cwd=str(seal_repo), capture_output=True, timeout=60)
    commit_result = subprocess.run(
        ["git", "commit", "-m", f"seal(syngrep): {source.stem} sc={sc_hash_16}"],
        cwd=str(seal_repo),
        capture_output=True,
        text=True,
        timeout=60,
    )
    if commit_result.returncode != 0:
        result = {
            "status": "SEAL_FAIL",
            "error": commit_result.stderr.strip(),
            "intent_hash": INTENT_HASH,
            "timestamp_utc": now_utc(),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    show_result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(seal_repo),
        capture_output=True,
        text=True,
        timeout=60,
    )
    commit_sha = show_result.stdout.strip() if show_result.returncode == 0 else ""

    result = {
        "status": "SEAL_PASS",
        "source_hash": hashes["source_hash"],
        "sc_hash": hashes["sc_hash"],
        "seal_dir": str(seal_dir),
        "commit": commit_sha,
        "intent_hash": INTENT_HASH,
        "timestamp_utc": now_utc(),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
