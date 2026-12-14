#!/usr/bin/env python3
"""
mcp-filesystem-server — Serveur MCP filesystem scope par strate L*.

Expose les outils read/write/glob/grep restreints aux allowedDirectories
declarees (C:/DevTools et D:/DO/WEB/TOOLS/L{0-6}/*).
"""

from __future__ import annotations

import json
import os
import sys
from fnmatch import fnmatch
from pathlib import Path
from typing import Any

ALLOWED_DIRECTORIES = [
    "C:/DevTools",
    "D:/DO/WEB/TOOLS/L0-CANON",
    "D:/DO/WEB/TOOLS/L1-INFRA",
    "D:/DO/WEB/TOOLS/L2-PLATFORM",
    "D:/DO/WEB/TOOLS/L3-CITIZENS",
    "D:/DO/WEB/TOOLS/L4-TOOLS",
    "D:/DO/WEB/TOOLS/L5-ARCHIVE",
    "D:/DO/WEB/TOOLS/L6-WORK",
]

ALLOWED_DIRS = [Path(d) for d in ALLOWED_DIRECTORIES]


def _is_allowed(path: Path) -> bool:
    """Verifie qu'un chemin est sous l'une des racines autorisees."""
    resolved = path.resolve()
    for base in ALLOWED_DIRS:
        try:
            resolved.relative_to(base.resolve())
            return True
        except ValueError:
            continue
    return False


def _error(code: str, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "error": {"code": code, "message": message}}


def _result(result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "result": result}


def _handle_list_tools() -> dict[str, Any]:
    return _result(
        {
            "tools": [
                {
                    "name": "read",
                    "description": "Lit un fichier dans une racine autorisee",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "Chemin absolu du fichier"}
                        },
                        "required": ["path"],
                    },
                },
                {
                    "name": "write",
                    "description": "Ecrit un fichier dans une racine autorisee",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "Chemin absolu du fichier"},
                            "content": {"type": "string", "description": "Contenu a ecrire"},
                        },
                        "required": ["path", "content"],
                    },
                },
                {
                    "name": "glob",
                    "description": "Liste des fichiers correspondant a un pattern dans une racine autorisee",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "pattern": {"type": "string", "description": "Pattern glob"},
                            "path": {
                                "type": "string",
                                "description": "Racine de recherche (par defaut la premiere autorisee)",
                            },
                        },
                        "required": ["pattern"],
                    },
                },
                {
                    "name": "grep",
                    "description": "Recherche un motif dans un fichier d'une racine autorisee",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "pattern": {"type": "string", "description": "Motif regex"},
                            "path": {"type": "string", "description": "Chemin absolu du fichier"},
                        },
                        "required": ["pattern", "path"],
                    },
                },
            ]
        }
    )


def _handle_read(args: dict[str, Any]) -> dict[str, Any]:
    path = Path(args["path"])
    if not _is_allowed(path):
        return _error(-32603, f"Path not allowed: {path}")
    if not path.exists() or not path.is_file():
        return _error(-32602, f"File not found: {path}")
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return _error(-32603, f"Read error: {exc}")
    return _result({"content": content, "path": str(path)})


def _handle_write(args: dict[str, Any]) -> dict[str, Any]:
    path = Path(args["path"])
    if not _is_allowed(path):
        return _error(-32603, f"Path not allowed: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(args["content"], encoding="utf-8")
    return _result({"ok": True, "path": str(path)})


def _handle_glob(args: dict[str, Any]) -> dict[str, Any]:
    pattern = args["pattern"]
    root = Path(args.get("path", ALLOWED_DIRECTORIES[0]))
    if not _is_allowed(root):
        return _error(-32603, f"Root not allowed: {root}")
    matches = [str(p) for p in root.rglob(pattern) if p.is_file()]
    return _result({"matches": matches})


def _handle_grep(args: dict[str, Any]) -> dict[str, Any]:
    import re

    path = Path(args["path"])
    if not _is_allowed(path):
        return _error(-32603, f"Path not allowed: {path}")
    if not path.exists() or not path.is_file():
        return _error(-32602, f"File not found: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return _error(-32603, f"Read error: {exc}")
    try:
        regex = re.compile(args["pattern"])
    except re.error as exc:
        return _error(-32602, f"Invalid regex: {exc}")
    lines = [
        {"line": i + 1, "text": line}
        for i, line in enumerate(text.splitlines())
        if regex.search(line)
    ]
    return _result({"matches": lines, "path": str(path)})


def _process_message(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    params = message.get("params", {}) or {}

    if method == "initialize":
        return _result(
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "mcp-filesystem-server", "version": "1.0.0"},
            }
        )
    if method == "tools/list":
        return _handle_list_tools()
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {}) or {}
        if name == "read":
            return _handle_read(args)
        if name == "write":
            return _handle_write(args)
        if name == "glob":
            return _handle_glob(args)
        if name == "grep":
            return _handle_grep(args)
        return _error(-32601, f"Unknown tool: {name}")
    if method == "shutdown":
        return _result(None)
    return _error(-32601, f"Unknown method: {method}")


def main() -> None:
    """Boucle stdio JSON-RPC."""
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(
                json.dumps({"jsonrpc": "2.0", "error": {"code": -32700, "message": "Parse error"}})
                + "\n"
            )
            sys.stdout.flush()
            continue
        response = _process_message(message)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
