# Plan — Classification des entrées non committées et intégration du gate post-mortem (version cible)

## Contexte
Repo cible : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` (`gerivdb/SKILLS`).
Branche : `main`, alignée sur `origin/main` (`0 ahead`, `0 behind`).
7 commits poussés sur `origin/main` (Phases 8 à 14).

Working tree final : 2 entrées keep documentées :
- `cdp-manifest-auto-fixer` (dossier contenant `auto_fix_manifests.py`, `SKILL.md`, `REPO.yaml`)
- `mcp-google-appscript` (dossier contenant `node_modules`, `.gitignore` interne, `package.json`, etc.)

Statut Git exact à confirmer (pré-requis) via `git ls-files --stage cdp-manifest-auto-fixer mcp-google-appscript` :
- **Cas A** : dossiers **untracked** (non dans l'index) contenant un `.git` interne.
- **Cas B** : **gitlinks / submodules** (mode 160000 dans l'index).

## État des commits (Phases 8-14, poussés sur origin/main)
| Commit | Phase | Contenu |
|--------|-------|---------|
| `ade8428` | 8 | gate post-mortem sync + routine pré-push (ÉTAPE-0) |
| `1bd167c` | 9 | plans, artefacts et scripts divers |
| `68ab974` | 10 | SKILLs git-pr et native gericode |
| `4d1625b` | 11 | dossiers natifs gericode et outils git |
| `dbbaa6c` | 12 | entrants cdp-manifest, mcp-google-appscript, scripts .kilo |
| `74b6072` | 13 | `.gitignore` (artefacts DAX + caches Python) |
| `b3fcffc` | — | retrait des caches Python de l'index (ignores) |

## Décision sur les 2 dossiers restants (keep)
- `cdp-manifest-auto-fixer` : keep — sous-projet autonome, ne doit pas être fusionné dans ce repo principal.
- `mcp-google-appscript` : keep — sous-projet autonome avec `node_modules` et `.gitignore` interne, ne doit pas être fusionné.

Justification : ce sont des dépôts séparés. Les committer dans ce repo créerait un mélange incohérent. Ils restent en working tree (keep) et doivent être exclus du périmètre CI / packaging / release.

## Mises à jour requises (résolution Cas A vs Cas B)

### Pré-requis : vérifier le statut Git exact
Exécuter :
```
git ls-files --stage cdp-manifest-auto-fixer mcp-google-appscript
```
- Si retour vide pour les deux → **Cas A (untracked)**.
- Si retour avec mode `160000` → **Cas B (gitlinks / submodules trackés)**.

### Cas A (untracked) — application
1. Ajouter à `.gitignore` :
   ```
   # Submodules externes — keep en working tree, non committés dans ce repo
   cdp-manifest-auto-fixer/
   mcp-google-appscript/
   ```
2. Dans `git-pre-push-routine\SKILL.md` (ÉTAPE-0), appeler le gate avec `-ExpectedDirty 0` :
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\scripts\post-mortem-verify-sync.ps1" -Repo "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS" -ExpectedDirty 0
   ```

### Cas B (gitlinks / submodules trackés) — application
1. **Ne pas** ajouter à `.gitignore` (sans effet sur les gitlinks).
2. Configurer `ignore = dirty` dans `.gitmodules` pour chacun, OU garder `-ExpectedDirty 2` dans `git-pre-push-routine\SKILL.md`.
3. Si `-ExpectedDirty 2` est retenu, le gate doit vérifier **nominativement** les 2 dossiers (pas un simple compteur) pour éviter de masquer un autre fichier modifié.

### Évolutions du gate `post-mortem-verify-sync.ps1` (valable pour les deux cas)
- Faire évoluer le verdict de `BLOQUÉ` vers `PASS (2 known keep)` quand le dirty tree correspond exactement à la baseline attendue (noms des 2 dossiers connus).
- Retourner `BLOQUÉ` uniquement en cas d'écart par rapport à la baseline (dossier manquant, fichier supplémentaire, nombre différent).
- Le script accepte déjà `-ExpectedDirty` ; il doit être complété par une vérification nominative des chemins keep.

### Design et engineering (ancrage)
- Ajouter une section dédiée dans `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\AGENTS.md` listant `cdp-manifest-auto-fixer` et `mcp-google-appscript` comme *submodules externes hors périmètre CI/packaging/release*.
- Vérifier que les scripts de build/packaging et workflows `.github/workflows/` les excluent explicitement.
- Si un suivi de version est nécessaire, les convertir en `git submodule` officiels (`git submodule add`).

## Critères d'acceptation (version cible)
- Le statut Git exact des 2 dossiers est confirmé (Cas A ou Cas B).
- Selon le cas : `.gitignore` mis à jour (Cas A) OU `.gitmodules` configuré / `-ExpectedDirty 2` avec vérification nominative (Cas B).
- `git-pre-push-routine\SKILL.md` appelle le gate avec le bon `-ExpectedDirty` (0 ou 2).
- Le gate retourne `PASS (2 known keep)` en situation nominale, `BLOQUÉ` en cas d'écart.
- `main` == `origin/main` (`0 ahead`, `0 behind`).
- `AGENTS.md` documente les 2 sous-projets comme hors périmètre CI/packaging/release.

## Plan file
`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797284426904-post-mortem-gate-classification.md`
