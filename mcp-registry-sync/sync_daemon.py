#!/usr/bin/env python3
"""
sync_daemon.py — Synchronisation du registre MCP entre GATEWAY-MANAGER et DAX.

Interroge l'endpoint de découverte du gateway (port 9000) toutes les 5 minutes
et met à jour la table mcp_sellers de DAX avec le statut et l'horodatage.

Usage:
    python sync_daemon.py          # Boucle infinie (polling 5 min)
    python sync_daemon.py --once   # Un seul cycle puis sortie
"""
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
GATEWAY_URL = "http://127.0.0.1:9000"
POLL_INTERVAL = 300  # 5 minutes


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_gateway_backends() -> dict | None:
    """Interroge l'endpoint de découverte du gateway et retourne les backends."""
    try:
        req = urllib.request.Request(f"{GATEWAY_URL}/backends")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except (urllib.error.URLError, ConnectionRefusedError, OSError) as e:
        print(f"[{utc_now()}] Gateway injoignable : {e}")
        return None
    except Exception as e:
        print(f"[{utc_now()}] Erreur inattendue : {e}")
        return None


def extract_backend_info(data: dict) -> dict[str, dict]:
    """Extrait les infos des backends depuis la réponse du gateway."""
    backends = {}
    # La structure peut varier selon l'implémentation du gateway
    if isinstance(data, dict):
        # Cas 1: data = {"backends": {...}}
        if "backends" in data and isinstance(data["backends"], dict):
            for name, cfg in data["backends"].items():
                backends[name] = {
                    "status": cfg.get("status", "unknown"),
                    "type": cfg.get("type", "stdio"),
                    "command": cfg.get("command", ""),
                }
        # Cas 2: data = {"filesystem": {...}, "nexus_query": {...}}
        else:
            for name, cfg in data.items():
                if isinstance(cfg, dict):
                    backends[name] = {
                        "status": cfg.get("status", "unknown"),
                        "type": cfg.get("type", "stdio"),
                        "command": cfg.get("command", ""),
                    }
    return backends


def update_dax(backends: dict[str, dict]) -> None:
    """Met à jour la table mcp_servers de DAX avec les infos du gateway."""
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()

    now = utc_now()

    # Récupérer les serveurs existants dans DAX
    cur.execute("SELECT server_name FROM mcp_servers")
    existing = {row[0] for row in cur.fetchall()}

    for name, info in backends.items():
        status = "actif" if info.get("status") in ("active", "actif", "configured") else "inactif"

        if name in existing:
            cur.execute(
                """
                UPDATE mcp_servers
                SET status = ?, last_validated_utc = ?
                WHERE server_name = ?
                """,
                (status, now, name),
            )
        else:
            cur.execute(
                """
                INSERT INTO mcp_servers
                (server_name, backend_type, command, url, status, hash_sha256,
                 last_validated_utc, source_file, capabilities)
                VALUES (?, ?, ?, ?, 'actif', ?, ?, ?, ?)
                """,
                (
                    name,
                    info.get("type", "stdio"),
                    info.get("command", ""),
                    f"{GATEWAY_URL}/mcp/{name}",
                    status,
                    "",
                    now,
                    "gateway-registry-sync",
                    info.get("capabilities", ""),
                ),
            )

    conn.commit()
    conn.close()


def mark_all_inactive() -> None:
    """Marque tous les serveurs comme inactifs si le gateway est injoignable."""
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()
    cur.execute(
        "UPDATE mcp_servers SET status = 'inactif', last_validated_utc = ?",
        (utc_now(),),
    )
    conn.commit()
    conn.close()


def sync_once() -> int:
    """Effectue un cycle de synchronisation unique."""
    print(f"[{utc_now()}] Début de la synchronisation MCP → DAX")

    data = fetch_gateway_backends()
    if data is None:
        print(f"[{utc_now()}] Gateway injoignable, marquage de tous les serveurs comme inactifs")
        mark_all_inactive()
        return 1

    backends = extract_backend_info(data)
    print(f"[{utc_now()}] {len(backends)} backend(s) découvert(s) via le gateway")

    update_dax(backends)
    print(f"[{utc_now()}] Table mcp_servers mise à jour dans DAX")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        return sync_once()

    print(f"[{utc_now()}] Daemon mcp-registry-sync démarré (polling {POLL_INTERVAL}s)")
    try:
        while True:
            sync_once()
            time.sleep(POLL_INTERVAL)
    except KeyboardInterrupt:
        print(f"[{utc_now()}] Daemon arrêté par l'utilisateur")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
