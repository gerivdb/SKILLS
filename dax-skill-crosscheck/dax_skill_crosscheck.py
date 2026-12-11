#!/usr/bin/env python3
"""
dax_skill_crosscheck.py — Contrôle croisé des skills référencés dans DAX_REGISTRE.yaml.
Vérifie que chaque skill référencé dans DAX_REGISTRE.yaml existe réellement dans L4-TOOLS/SKILLS (skills-index.json).
Usage : python dax_skill_crosscheck.py [dax_registre_path] [skills_index_path]
Code de retour : 0 = tous les skills existent, 1 = skill(s) manquant(s)
"""

import json
import re
import sys
from pathlib import Path

DAX_REGISTRE_DEFAULT = Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/DAX_REGISTRE.yaml")
SKILLS_INDEX_DEFAULT = Path("D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS/skills-index.json")


def main():
    dax_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DAX_REGISTRE_DEFAULT
    skills_index_path = Path(sys.argv[2]) if len(sys.argv) > 2 else SKILLS_INDEX_DEFAULT

    if not dax_path.exists():
        print(f"ERREUR: fichier introuvable : {dax_path}")
        return 1
    if not skills_index_path.exists():
        print(f"ERREUR: fichier introuvable : {skills_index_path}")
        return 1

    # Lire DAX_REGISTRE.yaml
    with open(dax_path, "r", encoding="utf-8") as f:
        dax_content = f.read()

    # Extraire toutes les références aux skills (patterns skill-*.yaml ou skill-*)
    skill_refs = set()
    # Pattern 1: skill-*.yaml
    for m in re.finditer(r'skill-[\w-]+\.yaml', dax_content):
        skill_refs.add(m.group(0))
    # Pattern 2: skill-* (sans .yaml)
    for m in re.finditer(r'skill-[\w-]+', dax_content):
        skill_refs.add(m.group(0))

    # Lire skills-index.json
    with open(skills_index_path, "r", encoding="utf-8") as f:
        skills_index = json.load(f)
    registered_skills = set(skills_index.get("skills", {}).keys())

    if not skill_refs:
        print("Aucune référence à un skill trouvée dans DAX_REGISTRE.yaml")
        print("Contrôle croisé validé (aucune compétence à vérifier)")
        return 0

    manquants = []
    trouves = []
    for ref in sorted(skill_refs):
        # Normaliser le nom : enlever .yaml si présent
        nom = ref.replace(".yaml", "")
        if nom in registered_skills:
            trouves.append(nom)
        else:
            manquants.append(nom)

    print(f"Références aux skills dans DAX_REGISTRE.yaml : {len(skill_refs)}")
    print(f"Skills trouvés dans skills-index.json : {len(trouves)}")
    for nom in trouves:
        print(f"  OK : {nom}")
    if manquants:
        print(f"Skills manquants : {len(manquants)}")
        for nom in manquants:
            print(f"  MANQUANT : {nom}")
        return 1

    print("Contrôle croisé validé : tous les skills référencés existent dans L4-TOOLS/SKILLS")
    return 0


if __name__ == "__main__":
    exit(main())
