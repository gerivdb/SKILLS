# SKILL — m3tree-citizen

## Description
Compétence L4 de wrapper pour le citizen `M3_TREE` (intégrité structurelle des citoyens L3). Permet à Kilo de vérifier la structure des citoyens avant toute création ou modification.

## Rôle
Garantit l'intégrité structurelle des citoyens L3 : un fichier par citizen, schéma cohérent, pas de doublons de noms propres, aucun fichier binaire.

## Capacités exposées
- `citizen_structure_validate` — Vérification de la structure des citoyens
- `duplicate_detection` — Détection de doublons de noms propres
- `naming_convention_check` — Vérification des conventions de nommage
- `binary_file_scan` — Scan des fichiers binaires interdits

## Déclencheurs (invoke_when)
- `citizen_create` — Création d'un nouveau citizen
- `citizen_modify` — Modification d'un citizen existant
- `structure_audit` — Audit structurel périodique

## Dépendances
- `CITIZENS.yaml` — Registre canonique des citoyens
- `REGISTRY.yaml` — Registre modulaire des citoyens
- `GOVERNANCE-HUB` — Règles de gouvernance et ADR

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Un citizen = un répertoire dédié sous citizens/

## Fichiers
- `m3tree-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen M3_TREE
- `tests/test_m3tree_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-M3-TREE-CITIZEN`
- IntentHash : `0xM3_TREE_CITIZEN_20261211`
- M3 rôle : `tree`
