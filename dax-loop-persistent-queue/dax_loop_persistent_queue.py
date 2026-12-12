#!/usr/bin/env python3
"""
dax_loop_persistent_queue.py — File locale persistante horodatée UTC.
Permet de reprendre proprement une tâche interrompue sans HITL.
Chaque entrée est journalisée avec : identifiant de tâche, statut, horodatage UTC,
hash SHA-256 du contenu, et étape courante.
Usage : python dax_loop_persistent_queue.py <action> <task_id> [contenu]
Actions : enqueue, dequeue, status, complete
"""

import json
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path

QUEUE_DIR = Path("dax_captures")
QUEUE_FILE = QUEUE_DIR / "task_queue.jsonl"


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def hash_sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    if len(sys.argv) < 3:
        print("Usage: python dax_loop_persistent_queue.py <enqueue|dequeue|status|complete> <task_id> [contenu]")
        return 1

    action = sys.argv[1]
    task_id = sys.argv[2]
    contenu = sys.argv[3] if len(sys.argv) > 3 else ""

    if not QUEUE_DIR.exists():
        QUEUE_DIR.mkdir(parents=True, exist_ok=True)

    if action == "enqueue":
        entry = {
            "action": "enqueue",
            "task_id": task_id,
            "contenu": contenu,
            "statut": "en_cours",
            "horodatage_utc": now_utc(),
            "hash_sha256": hash_sha256(f"{task_id}|{contenu}|{now_utc()}")
        }
        with open(QUEUE_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"Tâche {task_id} enfilee avec statut 'en_cours'")
        print(f"  Hash SHA-256 : {entry['hash_sha256']}")
        print(f"  Horodatage UTC : {entry['horodatage_utc']}")
        return 0

    elif action == "dequeue":
        if not QUEUE_FILE.exists():
            print("Aucune file de tâches trouvée")
            return 1
        entries = []
        found = False
        with open(QUEUE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                entry = json.loads(line)
                if entry.get("task_id") == task_id and entry.get("statut") == "en_cours":
                    entry["statut"] = "en_cours_repris"
                    entry["horodatage_reprise_utc"] = now_utc()
                    found = True
                entries.append(json.dumps(entry, ensure_ascii=False))
        if not found:
            print(f"Aucune tâche en cours trouvée pour {task_id}")
            return 1
        with open(QUEUE_FILE, "w", encoding="utf-8") as f:
            for line in entries:
                f.write(line + "\n")
        print(f"Tâche {task_id} reprise (statut 'en_cours_repris')")
        return 0

    elif action == "status":
        if not QUEUE_FILE.exists():
            print("Aucune file de tâches trouvée")
            return 1
        with open(QUEUE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                entry = json.loads(line)
                if entry.get("task_id") == task_id:
                    print(f"Tâche {task_id} :")
                    print(f"  Statut : {entry.get('statut')}")
                    print(f"  Contenu : {entry.get('contenu', '')[:200]}")
                    print(f"  Horodatage UTC : {entry.get('horodatage_utc')}")
                    print(f"  Hash SHA-256 : {entry.get('hash_sha256')}")
                    return 0
        print(f"Aucune tâche trouvée pour {task_id}")
        return 1

    elif action == "complete":
        if not QUEUE_FILE.exists():
            print("Aucune file de tâches trouvée")
            return 1
        entries = []
        found = False
        with open(QUEUE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                entry = json.loads(line)
                if entry.get("task_id") == task_id:
                    entry["statut"] = "termine"
                    entry["horodatage_fin_utc"] = now_utc()
                    found = True
                entries.append(json.dumps(entry, ensure_ascii=False))
        if not found:
            print(f"Aucune tâche trouvée pour {task_id}")
            return 1
        with open(QUEUE_FILE, "w", encoding="utf-8") as f:
            for line in entries:
                f.write(line + "\n")
        print(f"Tâche {task_id} marquee comme terminee")
        return 0

    else:
        print(f"Action inconnue : {action}")
        return 1


if __name__ == "__main__":
    exit(main())
