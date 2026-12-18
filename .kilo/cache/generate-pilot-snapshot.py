#!/usr/bin/env python3
"""Générateur de snapshot pilote déterministe (Phase 1, Constellation).

Lit les entrées depuis pilot-inputs-2026-12-17-2300.json et régénère
le snapshot JSON dans le même dossier cache. Le champ snapshot_sha256 est
le hash SHA-256 du document sérialisé (sort_keys, séparateurs compacts)
avec le champ snapshot_sha256 lui-même exclu (auto-référence brisée).

Usage :
    python generate-pilot-snapshot.py [--inputs <path>] [--output <path>]
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
EXPECTED_HASH = "182749dbda09adc24bec9d8dce97c0fe4e00aa85d560c24e510f9b09ddd02f30"


def canonical_hash(data: dict) -> str:
    """Hash SHA-256 du document sans le champ snapshot_sha256,
    sérialisé avec sort_keys + séparateurs compacts, UTF-8."""
    data_without = {k: v for k, v in data.items() if k != "snapshot_sha256"}
    payload = json.dumps(data_without, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Regénère le snapshot pilote déterministe")
    parser.add_argument("--inputs", default=str(SCRIPT_DIR / "pilot-inputs-2026-12-17-2300.json"))
    parser.add_argument("--output", default=str(SCRIPT_DIR / "pilot-snapshot-2026-12-17-2300.json"))
    args = parser.parse_args()

    inputs_path = Path(args.inputs)
    output_path = Path(args.output)

    if not inputs_path.exists():
        print(f"[ERREUR] Fichier d'entrées introuvable : {inputs_path}", file=sys.stderr)
        return 1

    with inputs_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # Passe 1 : calcul du hash sur le document sans snapshot_sha256
    snapshot_hash = canonical_hash(data)

    # Passe 2 : injecter le hash calculé, ré-sérialiser, re-hasher (stabilité)
    data_with_hash = dict(data)
    data_with_hash["snapshot_sha256"] = snapshot_hash
    payload = json.dumps(data_with_hash, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    with output_path.open("w", encoding="utf-8") as f:
        f.write(payload)

    # Vérification double passe : relire, re-calculer hash sans snapshot_sha256
    with output_path.open("r", encoding="utf-8") as f:
        data_again = json.load(f)
    snapshot_hash_again = canonical_hash(data_again)

    print(f"[GENERATEUR] {Path(__file__).resolve()}")
    print(f"[ENTRÉES]   {inputs_path.resolve()}")
    print(f"[SORTIE]    {output_path.resolve()}")
    print(f"[HASH]      {snapshot_hash}")
    print(f"[HASH-2]    {snapshot_hash_again}")
    print(f"[STABLE]    {'OUI' if snapshot_hash == snapshot_hash_again else 'NON'}")
    print(f"[ATTENDU]   {EXPECTED_HASH}")
    print(f"[CORRESPOND]{'OUI' if snapshot_hash == EXPECTED_HASH else 'NON'}")

    if snapshot_hash != snapshot_hash_again:
        print("[ERREUR] Le rebuild n'est pas déterministe (hash instable entre deux passes)", file=sys.stderr)
        return 1

    if snapshot_hash != EXPECTED_HASH:
        print("[ERREUR] Le hash régénéré ne correspond pas au hash Temp de référence", file=sys.stderr)
        return 1

    print("[OK] Snapshot pilote régénéré de manière déterministe, hash stable et conforme.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
