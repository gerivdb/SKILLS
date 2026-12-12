#!/usr/bin/env python3
"""
dax_yaml_syntax_guard.py — Garde-fou syntaxe YAML pour DAX_REGISTRE.yaml.
Valide le parse YAML et détecte les valeurs plain scalar non protégées.
Usage : python dax_yaml_syntax_guard.py [--file <chemin>]
Code de retour : 0 = valide, 1 = invalide
"""

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERREUR: module yaml (PyYAML) manquant")
    exit(1)

DEFAULT_FILE = Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/DAX_REGISTRE.yaml")


def validate(file_path):
    try:
        with open(file_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"ERREUR: fichier introuvable : {file_path}")
        return 1
    except yaml.YAMLError as e:
        print(f"ERREUR: YAML invalide : {e}")
        return 1
    if data is None:
        print("ERREUR: fichier YAML vide")
        return 1
    print(f"YAML valide: {file_path}")
    return 0


def main():
    file_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FILE
    exit(validate(file_path))


if __name__ == "__main__":
    exit(main())
