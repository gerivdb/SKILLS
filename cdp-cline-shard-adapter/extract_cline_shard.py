#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extract_cline_shard.py — Skill cdp-cline-shard-adapter
Extraction normalisée d'une session Cline (IDE VS Code) depuis le stockage local du workspace.
Usage: python extract_cline_shard.py --cline-dir <repertoire_sessions> [--session-id <id>] [--out <fichier.json>]

Contrat :
- Une seule passe par exécution (pas de boucle infinie).
- Lecture seule : lecture des fichiers de session Cline sur disque.
- Hash SHA-256 calcule cote Python sur last_message_text.
- Produit un JSON normalise conforme au schema Shard Manager Supérieur.
- Pas de CDP (Cline est une extension IDE, pas une page web).
"""

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_json_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def extract_last_message(data):
    """Extrait le dernier message d'une session Cline depuis sa structure JSON."""
    if not isinstance(data, dict):
        return None, None, None, None

    # Champs communs dans une session Cline
    session_id = data.get("id") or data.get("sessionId") or data.get("session_id")
    title = data.get("title") or data.get("name") or "Cline session"

    # Dernier message : chercher dans messages[] ou conversation[]
    messages = data.get("messages") or data.get("conversation") or data.get("history") or []
    last_message_text = ""
    if isinstance(messages, list) and len(messages) > 0:
        last = messages[-1]
        if isinstance(last, dict):
            last_message_text = last.get("content") or last.get("text") or last.get("message") or ""
        elif isinstance(last, str):
            last_message_text = last

    url = data.get("workspace") or data.get("rootPath") or ""
    return session_id, title, last_message_text, url


def extract_shard(cline_dir, session_id_filter=None):
    """Une seule passe d'extraction sur le repertoire des sessions Cline."""
    if not os.path.isdir(cline_dir):
        return {"ok": False, "error": f"CLINE_DIR_NOT_FOUND: {cline_dir}", "shard": None}

    # Lister les fichiers de session candidates
    candidates = []
    for name in os.listdir(cline_dir):
        path = os.path.join(cline_dir, name)
        if os.path.isfile(path) and name.lower().endswith(".json"):
            data = read_json_file(path)
            if data is not None:
                candidates.append((name, path, data))

    if not candidates:
        return {"ok": False, "error": "CLINE_NO_SESSION_FILES", "shard": None}

    # Si un filtre session-id est fourni, chercher celui-ci
    selected = None
    if session_id_filter:
        for name, path, data in candidates:
            sid, _, _, _ = extract_last_message(data)
            if sid and str(sid) == str(session_id_filter):
                selected = (name, path, data)
                break
        if not selected:
            return {"ok": False, "error": f"CLINE_SESSION_NOT_FOUND: {session_id_filter}", "shard": None}
    else:
        # Prendre le fichier le plus recent par date de modification
        selected = max(candidates, key=lambda c: os.path.getmtime(c[1]))

    name, path, data = selected
    sid, title, last_message_text, url = extract_last_message(data)

    session_id = sid or name.replace(".json", "")
    short_id = session_id[:12] if session_id else "unknown"

    status = "active" if last_message_text and len(last_message_text) > 0 else "closed"

    shard = {
        "playground": "cline",
        "session_id": session_id,
        "short_id": short_id,
        "title": title,
        "url": url,
        "last_message_text": last_message_text,
        "last_message_hash_sha256": sha256(last_message_text) if last_message_text else "",
        "status": status,
        "utc_extraction": datetime.now(timezone.utc).isoformat()
    }
    return {"ok": True, "shard": shard, "error": None}


def main():
    parser = argparse.ArgumentParser(description="Extraction normalisee shard Cline depuis stockage local IDE")
    parser.add_argument("--cline-dir", required=True, help="Repertoire contenant les fichiers de session Cline (.json)")
    parser.add_argument("--session-id", default=None, help="ID de session Cline a extraire (optionnel, sinon le plus recent)")
    parser.add_argument("--out", default=None, help="Fichier de sortie JSON (optionnel, sinon stdout)")
    args = parser.parse_args()

    result = extract_shard(args.cline_dir, args.session_id)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
