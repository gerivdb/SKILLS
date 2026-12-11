#!/usr/bin/env python3
"""
dax_citizen_crosscheck.py — Contrôle croisé des citoyens référencés dans DAX_REGISTRE.yaml.
Vérifie que chaque citoyen référencé dans DAX_REGISTRE.yaml existe réellement dans L3-CITIZENS/VEX/vex.yaml.
Usage : python dax_citizen_crosscheck.py [dax_registre_path] [vex_yaml_path]
Code de retour : 0 = tous les citoyens existent, 1 = citoyen(s) manquant(s)
"""

import json
import re
import sys
from pathlib import Path

DAX_REGISTRE_DEFAULT = Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/DAX_REGISTRE.yaml")
VEX_YAML_DEFAULT = Path("D:/DO/WEB/TOOLS/L3-CITIZENS/VEX/vex.yaml")


def main():
    dax_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DAX_REGISTRE_DEFAULT
    vex_path = Path(sys.argv[2]) if len(sys.argv) > 2 else VEX_YAML_DEFAULT

    if not dax_path.exists():
        print(f"ERREUR: fichier introuvable : {dax_path}")
        return 1
    if not vex_path.exists():
        print(f"ERREUR: fichier introuvable : {vex_path}")
        return 1

    # Lire DAX_REGISTRE.yaml
    with open(dax_path, "r", encoding="utf-8") as f:
        dax_content = f.read()

    # Extraire toutes les références aux citizens (pattern citizen-*.yaml ou citizen-*)
    citizen_refs = set()
    for m in re.finditer(r'citizen-[\w-]+\.yaml', dax_content):
        citizen_refs.add(m.group(0))
    for m in re.finditer(r'citizen-[\w-]+', dax_content):
        citizen_refs.add(m.group(0))

    # Lire vex.yaml
    import yaml
    with open(vex_path, "r", encoding="utf-8") as f:
        vex_data = yaml.safe_load(f)
    registered_citizens = set()
    for citizen in vex_data.get("citizens", []):
        registered_citizens.add(citizen.get("name", ""))

    if not citizen_refs:
        print("Aucune référence à un citoyen trouvée dans DAX_REGISTRE.yaml")
        print("Contrôle croisé validé (aucun citoyen à vérifier)")
        return 0

    manquants = []
    trouves = []
    for ref in sorted(citizen_refs):
        nom = ref.replace(".yaml", "")
        if nom in registered_citizens:
            trouves.append(nom)
        else:
            manquants.append(nom)

    print(f"Références aux citizens dans DAX_REGISTRE.yaml : {len(citizen_refs)}")
    print(f"Citizens trouvés dans vex.yaml : {len(trouves)}")
    for nom in trouves:
        print(f"  OK : {nom}")
    if manquants:
        print(f"Citizens manquants : {len(manquants)}")
        for nom in manquants:
            print(f"  MANQUANT : {nom}")
        return 1

    print("Contrôle croisé validé : tous les citizens référencés existent dans L3-CITIZENS/VEX/vex.yaml")
    return 0


if __name__ == "__main__":
    exit(main())
