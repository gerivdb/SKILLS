# Chemin doré BDCP : pointeur

Ce document décrit le chemin doré (paved road) pour créer, valider, résoudre et auditer
un pointeur dans l'écosystème gerivdb, sans friction et sans HITL pour les opérations
de niveau vert.

## Étapes du chemin doré

1. **Créer le pointeur** dans le document source, en utilisant le template `templates/pointer-template.md`.
2. **Valider le pointeur** avec `engines/bdcp-risk-engine.py` pour déterminer le niveau de risque.
3. **Résoudre le pointeur** avec `engines/bdcp-resolver.py` (à créer) pour vérifier que la cible est accessible.
4. **Auditer le pointeur** avec `engines/bdcp-audit-engine.py` pour enregistrer la décision.
5. **Commiter et pousser** si autorisé (branche `feat/*` uniquement).

## Exemple d'utilisation

```powershell
# 1. Créer le pointeur dans le document
# 2. Valider le pointeur
python engines/bdcp-risk-engine.py --branch feat/mon-feature --operation push

# 3. Auditer le pointeur
python engines/bdcp-audit-engine.py --actor system --operation push --branch feat/mon-feature --risk-level vert --decision autorise --reason "Liste blanche feat/*"
```

## Règles du chemin doré

- Les opérations sur `feat/*` sont pré-approuvées (zone verte, pas de HITL).
- Les opérations sur `main` ou autres opérations sensibles nécessitent le clapet BDCP.
- Tout pointeur rompu doit faire l'objet d'un ticket de revue dans les 24h.
