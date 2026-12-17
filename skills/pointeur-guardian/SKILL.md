# Skill Pointeur Guardian — Vérification de liste blanche avant restriction BDCP

## Objectif

Ce skill vérifie qu'une opération sur une branche `feat/*` est autorisée par la liste blanche
d'exception BDCP avant d'appliquer toute restriction du clapet. Il est une spécialisation
du skill `bdcp-guardian` dédiée spécifiquement à la gestion des pointeurs.

## Déclencheur

Toute opération de push, commit ou merge ciblant une branche `feat/*` impliquant un pointeur.

## Comportement

1. Lire `GOVERNANCE-HUB/ADR/ADR-BDCP-EXCEPTION-LIST-20261217.md` pour obtenir la liste blanche.
2. Si la branche correspond à `feat/*` → autoriser sans clapet (zone verte HOTL).
3. Sinon → déléguer à l'engine de risque (`engines/bdcp-risk-engine.py`) pour déterminer le niveau.
4. Si niveau rouge → clapet fermé, HITL requis (mots-clés BDCP).
5. Si niveau jaune → revue asynchrone, pas de blocage synchro.

## Fichiers liés

- `GOVERNANCE-HUB/ADR/ADR-BDCP-EXCEPTION-LIST-20261217.md` — liste blanche
- `engines/bdcp-risk-engine.py` — détermination du niveau de risque
- `engines/bdcp-audit-engine.py` — journal d'audit des décisions

## Utilisation

```powershell
# Vérifier si une opération est autorisée sur une branche
.\check.ps1 -Branch "feat/mon-feature" -Operation "push"
```

## Règle de refroidissement

Après tout override d'urgence, un ticket de revue automatique est créé dans les 24h via l'API GitHub issue.
