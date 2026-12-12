---
name: nexus-core
description: Load when user mentions "NEXUS governance", "SOT conformity", "ECOS_ROOT", "φ-CPS", "ADR validation", "EPIC compliance".
---

# NEXUS Core

## Instructions

1. **Identifier la demande** : dépôt, EPIC ou ADR concerné.
2. **Consulter NEXUS** : `mcp_github get_file_contents` sur `gerivdb/NEXUS/ECOS_ROOT.json`.
3. **Valider la conformité** : vérifier IntentHash (`0x[A-Z_]+_φ[X.XXX]`) et seuil φ-CPS (≥ 4.559).
4. **Émettre le verdict** : `[CONFORME_NEXUS]`, `[À_VALIDER_NEXUS]` ou `[HORS_NEXUS]`.

## Règles

- Une EPIC > 10 Ko dans NEXUS est une spécification technique, pas un plan → externaliser vers DevTools.
- Tout fichier `.py` à la racine de NEXUS est un agent égaré → migrer vers BRAIN.
- Les configs d'outillage (`.kilo`, `.mcp`, `.rules`) doivent résider dans DevTools.

## Format de sortie

```markdown
## Verdict : [CONFORME_NEXUS | À_VALIDER_NEXUS | HORS_NEXUS]

### Justification
- Critère 1 : ...
- Critère 2 : ...

### Actions recommandées
1. ...
2. ...
```

## Exemples

- "Vérifie la conformité du dépôt X" → Auditer la structure, les EPICs et les dépendances.
- "Quel est le statut de l'ADR-0020 ?" → Lire et valider l'ADR.