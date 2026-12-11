#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_cline_disk_read.py — Validation empirique de la lecture disque Cline.
Chemin : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-cline-shard-adapter\validate_cline_disk_read.py

Valide empiriquement la lecture des fichiers de session Cline (.json) sur le
disque du workspace VS Code, en une seule passe sans boucle.

Usage: python validate_cline_disk_read.py --cline-dir <repertoire> \
    [--session-id <id>] [--out <fichier_json>]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_json_file(path: Path) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def extract_last_message(data: Any) -> Any:
    if not isinstance(data, dict):
        return None, None, None, None
    session_id = data.get("id") or data.get("sessionId") or data.get("session_id")
    title = data.get("title") or data.get("name") or "Cline session"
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


def validate_cline_disk_read(
    cline_dir: Path,
    session_id_filter: str | None = None,
) -> dict[str, Any]:
    """Valide la lecture des fichiers de session Cline sur disque."""
    if not cline_dir.is_dir():
        return {
            "ok": False,
            "error": f"CLINE_DIR_NOT_FOUND: {cline_dir}",
            "utc": _utc_now(),
        }

    candidates = []
    for name in os.listdir(cline_dir):
        path = cline_dir / name
        if path.is_file() and name.lower().endswith(".json"):
            data = read_json_file(path)
            if data is not None:
                candidates.append((name, str(path), data))

    if not candidates:
        return {
            "ok": False,
            "error": "CLINE_NO_SESSION_FILES",
            "utc": _utc_now(),
        }

    selected = None
    if session_id_filter:
        for name, path, data in candidates:
            sid, _, _, _ = extract_last_message(data)
            if sid and str(sid) == str(session_id_filter):
                selected = (name, path, data)
                break
        if not selected:
            return {
                "ok": False,
                "error": f"CLINE_SESSION_NOT_FOUND: {session_id_filter}",
                "utc": _utc_now(),
            }
    else:
        selected = max(candidates, key=lambda c: os.path.getmtime(c[1]))

    name, path, data = selected
    sid, title, last_message_text, url = extract_last_message(data)
    session_id = sid or name.replace(".json", "")

    return {
        "ok": True,
        "session_id": session_id,
        "short_id": session_id[:12] if session_id else "unknown",
        "title": title,
        "url": url,
        "last_message_text": last_message_text,
        "last_message_hash_sha256": _sha256(last_message_text) if last_message_text else "",
        "file_read": name,
        "file_path": path,
        "status": "active" if last_message_text and len(last_message_text) > 0 else "closed",
        "utc_validation": _utc_now(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validation empirique de la lecture disque Cline"
    )
    parser.add_argument("--cline-dir", required=True, type=Path,
                        help="Repertoire contenant les fichiers de session Cline (.json)")
    parser.add_argument("--session-id", default=None, help="ID de session Cline (optionnel)")
    parser.add_argument("--out", default=None, type=Path, help="Fichier de sortie JSON")
    args = parser.parse_args()

    result = validate_cline_disk_read(args.cline_dir, args.session_id)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
