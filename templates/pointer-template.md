# Template de pointeur

Ce template est utilisé pour déclarer un pointeur dans un document de gouvernance.
Il doit être rempli avec les valeurs appropriées pour chaque pointeur déclaré.

```yaml
pointer:
  id: ptr-YYYY-MM-DD-slug-cible
  type: document-ref  # git-commit, file-path, document-ref, registry-entry, merkle-link, http-url
  target: IDENTIFIANT_DE_LA_CIBLE
  target_repo: gerivdb/NOM_DU_REPO  # optionnel, requis si pointeur externe
  target_path: CHEMIN/DANS/LE_REPO  # optionnel, requis si pointeur externe
  resolution_mode: static  # static, dynamic
  validation_mode: hash  # hash, exists, timestamp, registry
  validation_value: VALEUR_DE_VALIDATION  # hash SHA-256, timestamp, etc.
  created_at: 2026-12-17T00:00:00Z
  created_by: gerivdb/GOVERNANCE-HUB
  status: valid  # valid, broken, stale, unknown
  last_verified_at: 2026-12-17T00:00:00Z
  last_verified_by: gerivdb/GOVERNANCE-HUB
  chain: false  # true si le pointeur désigne un autre pointeur
```

## Règles d'utilisation

1. Un pointeur doit toujours désigner une cible existante.
2. Un pointeur externe doit avoir `target_repo` et `target_path` renseignés.
3. Un pointeur statique doit avoir `validation_mode` = `hash` ou `exists`.
4. Un pointeur dynamique doit avoir `validation_mode` = `registry`.
5. Un pointeur avec `status` = `broken` doit avoir `last_verified_at` renseigné.
6. Un pointeur ne doit pas pointer vers un autre pointeur sauf `chain: true`.

## Exemple d'utilisation dans un document

```markdown
## Références

- Voir [ADR-002](ptr-2026-12-17-adr-002) pour plus de détails.
  pointer:
    id: ptr-2026-12-17-adr-002
    type: document-ref
    target: ADR-002
    target_repo: gerivdb/GOVERNANCE-HUB
    target_path: ADR/ADR-002-strate-clone-policy-20260622.md
    resolution_mode: static
    validation_mode: exists
    created_at: 2026-12-17T00:00:00Z
    created_by: gerivdb/GOVERNANCE-HUB
    status: valid
```
