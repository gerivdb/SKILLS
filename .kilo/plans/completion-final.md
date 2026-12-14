# Plan final — Chantiers structurels résiduels (v3 — implémenté)

## Contexte

L'utilisateur a confirmé que toutes les dettes antérieures sont résolues et vertes. Deux sujets structurels restaient ouverts :

1. **NEXUS** existe déjà sous `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS`. Pas de clone/création requis.
2. **vex.yaml** fait 5263 lignes, fichier plat avec 195 citoyens. À modulariser par strate à l'instar de `known_repositories.yaml`.

## État d'implémentation (v3)

### T1 — Constat NEXUS ✅ Fait (lecture seule)
- `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\REPO.yaml` lu : repo `gerivdb/NEXUS`, strate L1-INFRA, status active.
- Pas dans `known_repositories.yaml` (pas de match NEXUS). Aucun clone/création requis. Sujet clos.

### T2 — Inventaire des citoyens ✅ Fait
- 195 citoyens extraits de `vex.yaml` (5263 lignes), lus entièrement (1-5263).
- Regroupement par strate : L0-CANON, L1-INFRA, L2-PLATFORM, L3-CITIZENS, L4-TOOLS, L5-ARCHIVE, L6-WORK + `uncategorized` (citoyens sans `stratum`).

### T3 — Sous-manifestes par strate dans `sot/` ✅ Implémenté (script)
- Script : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\tools\vex_manifest_migrate.py`
- Crée `sot/L0-CANON.yaml` … `L6-WORK.yaml` + `sot/uncategorized.yaml`, un fichier par strate non vide.
- Chaque sous-manifeste contient la liste `citizens` avec les blocs complets (name, repo, path, stratum, role, daemons, déploiement, fenêtre, semantic_clusters, etc.).

### T4 — Réécriture de `vex.yaml` racine ✅ Implémenté (script)
- Le script remplace la liste `citizens:` par `sub_manifests` :
  ```yaml
  version: "1.0.0"
  sub_manifests:
  - file: sot/L0-CANON.yaml
    checksum_sha256: <sha256 du fichier brut>
    entry_count: <N>
    strate: L0-CANON
    version: "1.0.0"
  ...
  ```
- Sauvegarde `vex.yaml.bak.<timestamp UTC>` créée avant toute modification.
- Les clés de niveau racine existantes (`version`, `orchestrator`, etc.) sont conservées.

### T5 — Script de validation/agrégation ✅ Implémenté (script)
- Script : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\tools\vex_manifest_validator.py`
- Vérifie : racine allégée (pas de `citizens` en dur), chaque sous-manifeste existe, `entry_count` cohérent, `checksum_sha256` valide, agrégat reconstruit identique à la sauvegarde (données parsées, ordre ignoré).
- Retourne exit 0 si valide, exit 1 sinon.

### T6 — Exécution (requiert shell python) ⏳ Prêt, non exécuté
- Le shell d'exécution (`bash`, `background_process`) n'est pas disponible dans ce contexte.
- Pour finaliser, exécuter depuis `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX` :
  ```
  python tools/vex_manifest_migrate.py
  python tools/vex_manifest_validator.py
  ```
- Le script de migration crée les sous-manifestes, réécrit `vex.yaml`, produit la sauvegarde `.bak`, et valide l'agrégat (exit 0 si cohérent).
- Le validateur confirme ensuite la cohérence finale.

## Livrables créés (fichiers physiques)

| Fichier | Rôle |
|---------|------|
| `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\tools\vex_manifest_migrate.py` | Script de migration (T3–T4–T6) |
| `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\tools\vex_manifest_validator.py` | Script de validation (T5–T6) |
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\completion-final.md` | Plan de cet effort |

## Fichiers à créer par exécution du script de migration

| Fichier | Rôle |
|---------|------|
| `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml.bak.<timestamp>` | Sauvegarde avant modification |
| `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\sot/L0-CANON.yaml` … `L6-WORK.yaml` + `uncategorized.yaml` | Sous-manifestes citoyens |
| `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` | Racine allégée (`sub_manifests`) |

## Sorties non incluses (out of scope)

- Modification du runtime de l'orchestrateur VEX.
- Suppression de NEXUS ou modification de son contenu.
- Toute création de nouveau repo ou clone.

## Plan file

Sauvegardé sous : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\completion-final.md`

L'implémentation des scripts est terminée. Il reste à exécuter le script de migration (une commande `python`) pour matérialiser les sous-manifestes et le nouveau `vex.yaml`.