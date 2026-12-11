#!/usr/bin/env python3
"""
validate_mcp_config.py — Validation canonique des fichiers YAML de configuration MCP.

Utilisé par le skill mcp-yaml-validator pour s'assurer qu'aucun fichier YAML invalide
ne soit chargé par GATEWAY-MANAGER.

Usage:
    python validate_mcp_config.py <chemin/vers/fichier.yaml>

Code de retour:
    0 = Valide
    1 = Invalide (détail JSON sur stdout)
    2 = Erreur d'utilisation
"""
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print(json.dumps({"error": "pyyaml non installé"}))
    sys.exit(2)


def load_yaml(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_structure(data: dict) -> list[str]:
    """Vérifie que le YAML a la structure attendue (clé 'backends')."""
    errors = []
    if not isinstance(data, dict):
        errors.append("Le document YAML racine doit être un dictionnaire")
        return errors
    if "backends" not in data:
        errors.append("Clé 'backends' manquante dans le YAML")
        return errors
    if not isinstance(data["backends"], dict):
        errors.append("'backends' doit être un dictionnaire")
        return errors
    return errors


def validate_backend(name: str, cfg: dict) -> list[str]:
    """Valide un backend MCP.

    Structure attendue:
        backends:
          <name>:
            description: "..."
            enabled: true
            type: stdio
            command: ["node", "server.js"]   # obligatoire, liste non vide
            servers:
              <server_name>:
                name: "..."                  # obligatoire, string non vide
                type: stdio                  # obligatoire
                status: active               # recommandé
                capabilities: [...]          # recommandé
                tools: [...]                 # recommandé
    """
    errors = []
    if not isinstance(cfg, dict):
        errors.append(f"Backend '{name}' n'est pas un dictionnaire")
        return errors

    # Vérifier command au niveau du backend
    command = cfg.get("command")
    if not command or not isinstance(command, list) or len(command) == 0:
        errors.append(f"Backend '{name}' : champ 'command' manquant ou vide")

    # Vérifier les serveurs déclarés
    servers = cfg.get("servers", {})
    if not isinstance(servers, dict):
        errors.append(f"Backend '{name}' : 'servers' doit être un dictionnaire")
        return errors

    for server_name, server_cfg in servers.items():
        if not isinstance(server_cfg, dict):
            errors.append(f"Backend '{name}' : serveur '{server_name}' n'est pas un dictionnaire")
            continue
        sname = server_cfg.get("name")
        if not sname or not isinstance(sname, str):
            errors.append(f"Backend '{name}' : serveur '{server_name}' - champ 'name' manquant ou vide")
        stype = server_cfg.get("type")
        if not stype or not isinstance(stype, str):
            errors.append(f"Backend '{name}' : serveur '{server_name}' - champ 'type' manquant ou vide")

    return errors


def validate(path: Path) -> tuple[bool, list[str]]:
    """Valide un fichier YAML MCP. Retourne (valide, erreurs)."""
    errors = []

    if not path.exists():
        errors.append(f"Fichier introuvable : {path}")
        return False, errors

    try:
        data = load_yaml(path)
    except yaml.YAMLError as e:
        errors.append(f"Erreur de syntaxe YAML : {e}")
        return False, errors
    except Exception as e:
        errors.append(f"Erreur de lecture : {e}")
        return False, errors

    struct_errors = validate_structure(data)
    errors.extend(struct_errors)
    if struct_errors:
        return False, errors

    for name, cfg in data.get("backends", {}).items():
        errors.extend(validate_backend(name, cfg))

    return len(errors) == 0, errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python validate_mcp_config.py <chemin/vers/fichier.yaml>")
        return 2

    config_path = Path(sys.argv[1])
    ok, errors = validate(config_path)

    if ok:
        data = yaml.safe_load(open(config_path, "r", encoding="utf-8"))
        result = {
            "status": "OK",
            "file": str(config_path),
            "backends_count": len(data.get("backends", {})),
        }
        print(json.dumps(result, ensure_ascii=False))
        return 0
    else:
        result = {
            "status": "ERROR",
            "file": str(config_path),
            "errors": errors,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
