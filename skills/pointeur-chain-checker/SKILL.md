# Skill Pointeur Chain Checker — Vérification des chaînes de pointeurs interdites

## Objectif

Ce skill vérifie qu'aucun pointeur ne pointe vers un autre pointeur (chaînage interdit)
sauf déclaration explicite `chain: true`.

## Déclencheur

Déclenché sur tout commit contenant des déclarations de pointeurs.

## Comportement

1. Scanner les fichiers modifiés pour trouver les déclarations de pointeurs.
2. Pour chaque pointeur avec `chain: true`, vérifier que la cible est un autre pointeur valide.
3. Pour chaque pointeur sans `chain: true` qui pointe vers un autre pointeur, rejeter.

## Fichiers liés

- `engines/pointeur-chain-validator.py` — moteur de validation des chaînes de pointeurs

## Utilisation

```powershell
# Vérifier les chaînes de pointeurs dans un répertoire
.\check.ps1 -Directory "D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR"
```
