#!/usr/bin/env python3
# arbitrate_leases.py
# Agent Lease Arbiter - Chien de garde des baux leases.jsonl
# Conforme à la règle agent-lease-arbiter (intent_hash: 0xAGENT_LEASE_ARBITER_20261025)

import json
import os
import sys
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

REPO_ROOT = Path.cwd()
LEASES_FILE = REPO_ROOT / ".kilo" / "leases.jsonl"
QUEUE_FILE = REPO_ROOT / ".kilo" / ".mainline_queue.jsonl"
WAL_FILE = REPO_ROOT / ".kilo" / "leases_wal.jsonl"
T_MAX_MINUTES = 30

errors = []
leases_broken = []
leases_active = []
leases_stale = []
wal_entries = []


def now_utc():
    return datetime.now(timezone.utc)


def parse_jsonl(path):
    """Lit un fichier JSONL et retourne une liste d'objets."""
    records = []
    if not path.exists():
        return records
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                errors.append(f"JSON invalide dans {path}: {e}")
    return records


def append_jsonl(path, record):
    """Ajoute un enregistrement JSONL de manière atomique."""
    line = json.dumps(record, ensure_ascii=False)
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def is_process_alive(session_id):
    """Vérifie si un processus associé à la session est encore en cours."""
    try:
        result = subprocess.run(
            ["powershell", "-Command", f"Get-Process | Where-Object {{ $_.Id -eq {session_id} }} | Select-Object -First 1 Id"],
            capture_output=True, text=True, timeout=10
        )
        return bool(result.stdout.strip())
    except Exception:
        return False


def parse_lease_age(lease_record):
    """Calcule l'âge d'un bail en minutes."""
    ts = lease_record.get("timestamp") or lease_record.get("created_at") or lease_record.get("acquired_at")
    if not ts:
        return None
    try:
        if isinstance(ts, (int, float)):
            lease_dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        else:
            lease_dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return (now_utc() - lease_dt).total_seconds() / 60.0
    except Exception:
        return None


def write_wal(entry):
    """Écrit une entrée dans le WAL des arbitrages."""
    wal_entries.append(entry)
    append_jsonl(WAL_FILE, entry)


def break_lease(lease_record, reason):
    """Casse un bail obsolète et enregistre l'arbitrage."""
    session_id = lease_record.get("sessionId") or lease_record.get("session_id") or "unknown"
    file_path = lease_record.get("file") or lease_record.get("path") or "unknown"
    lease_id = lease_record.get("id") or lease_record.get("lease_id") or "unknown"

    entry = {
        "action": "force_break_lease",
        "lease_id": lease_id,
        "session_id": session_id,
        "file": file_path,
        "reason": reason,
        "timestamp_utc": now_utc().isoformat(),
        "arbiter": "agent-lease-arbiter",
    }
    write_wal(entry)
    leases_broken.append(entry)
    print(f"[LEASE-BREAK] Bail {lease_id} cassé pour session {session_id} sur {file_path} : {reason}")


def main():
    print(f"[AGENT-LEASE-ARBITER] Démarrage - T_MAX = {T_MAX_MINUTES} min")

    leases = parse_jsonl(LEASES_FILE)
    print(f"[AGENT-LEASE-ARBITER] {len(leases)} bail(x) lu(x) depuis leases.jsonl")

    for lease in leases:
        session_id = lease.get("sessionId") or lease.get("session_id") or "unknown"
        age_min = parse_lease_age(lease)

        # Cas 1 : pas de timestamp -> bail orphelin
        if age_min is None:
            break_lease(lease, "Bail orphelin sans horodatage")
            continue

        # Cas 2 : âge > T_MAX -> bail obsolète
        if age_min > T_MAX_MINUTES:
            # Vérifier si la session est toujours vivante
            session_alive = is_process_alive(session_id) if session_id != "unknown" else False
            if not session_alive:
                break_lease(lease, f"Session morte et bail obsolète ({age_min:.1f} min > {T_MAX_MINUTES} min)")
            else:
                leases_stale.append(lease)
                print(f"[LEASE-STALE] Session {session_id} vivante mais bail obsolète ({age_min:.1f} min)")
            continue

        # Cas 3 : bail actif et récent
        leases_active.append(lease)

    # Rapport final
    print("\n=== Rapport d'arbitrage des baux ===")
    print(f"leases_total : {len(leases)}")
    print(f"leases_active : {len(leases_active)}")
    print(f"leases_stale : {len(leases_stale)}")
    print(f"leases_broken : {len(leases_broken)}")
    print(f"wal_entries : {len(wal_entries)}")
    if errors:
        print("ERREURS :")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()