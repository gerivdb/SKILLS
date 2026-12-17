# Skill Pointeur Orphan Cleaner — Détection et réparation des pointeurs orphelins

## Objectif

Ce skill détecte les pointeurs dont la cible n'existe plus (pointeurs orphelins) et les répare
ou les marque comme obsolètes.

## Déclencheur

Déclenché périodiquement ou sur demande pour nettoyer les pointeurs orphelins dans le repo.

## Comportement

1. Scanner tous les fichiers `.md` et `.yaml` dans le repo pour trouver les pointeurs.
2. Pour chaque pointeur, vérifier si la cible existe.
3. Si la cible n'existe pas, marquer le pointeur comme `stale` ou le réparer avec une cible de substitution.
4. Générer un rapport des réparations effectuées.

## Fichiers liés

- `engines/pointeur-repair-engine.py` — moteur de réparation des pointeurs
- `engines/pointeur-orphan-detector.py` — moteur de détection des orphelins

## Utilisation

```powershell
# Vérifier et réparer les pointeurs orphelins dans un répertoire
.\check.ps1 -Directory "D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR"
```
