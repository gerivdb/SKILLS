# Plan — Correction des 7 dépôts non conformes dans stratum-index.json (suite T6)

## Contexte
La migration VEX (T1–T6) est terminée et validée (vex.yaml allégé, 6 sous-manifestes, checksums SHA-256 réels, validation agrégat identique exit 0). Il reste la dernière dette : `strate-guard --strict` et `index-drift-detector` signalent des écarts dans `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json`.

## Constat important (écart avec les hypothèses du plan initial)
Le plan initial affirme 7 dépôts non conformes : DevTools (à corriger), KG-TEST + PHOTON (à supprimer), 4 × ecos-sync-* (à supprimer). **La lecture réelle de stratum-index.json contredit ceci** :

- **DevTools** (ligne 107–119) : `stratum: "L4-TOOLS"`, `version: "1.0.0"`, `conforme: true` — déjà conforme, rien à corriger dans l'index.
- **KG-TEST** et **PHOTON** : **absents** de stratum-index.json (pas d'entrée à supprimer). Ils figurent dans `L4-TOOLS.yaml` (SOT) et dans les `derogations` de `corrections-appliquees.yaml`, et sont exclus du scan par `DEROGATIONS` dans `index-drift-detector.py` et `strate-guard.py`.
- **ecos-sync-*** : seule une entrée `ecos-multi-repo-sync-sovereign` (local_path `...\L4-TOOLS\ecos-sync`, stratum `L4-TOOLS`, `version: null`, `conforme: true`) existe dans l'index. Les 4 `ecos-sync-detect/resolve/push/validate` sont des entrées TOOL dans `L4-TOOLS.yaml` avec `local_path` sous `C:\DevTools\bin\`, pas des entrées d'index à supprimer.

**Conclusion** : le plan initial repose sur des hypothèses obsolètes. La vraie tâche est de relancer les détections pour obtenir l'état réel, puis corriger uniquement les écarts confirmés.

## Objectif
Faire sortir `strate-guard --strict` et `index-drift-detector` (détection, lecture seule) avec **exit 0** sur `stratum-index.json`.

## Fichiers concernés
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` (cible des corrections)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strate-guard.py` (détection + --fix)
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\repo-identity-guard\index-drift-detector.py` (détection + --repair)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\L4-TOOLS.yaml` (SOT, pour vérifier stratum/version réels)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\corrections-appliquees.yaml` (derogations, historique des corrections)

## Tâches atomiques

### T7.1 — Obtenir l'état réel (détection seule, lecture seule)
Exécuter dans l'ordre :
1. `python strate-guard.py --strict` depuis `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\`
2. `python index-drift-detector.py` (sans --repair) depuis le même répertoire ou par chemin absolu

Enregistrer les deux sorties (stdout + codes de sortie) comme preuve de l'état initial.

### T7.2 — Analyser les écarts réels
Comparer la sortie des détecteurs avec le contenu de `stratum-index.json` et des fichiers d'identité sur disque (`.repo-identity.yaml` / `REPO.yaml` dans chaque `local_path`). Pour chaque écart confirmé :
- `version: null` dans l'index alors que le fichier d'identité disque a `version` → corriger l'index (mettre la version réelle, `conforme: true`).
- `stratum: "?"` ou `stratum` incohérent avec le fichier disque → corriger l'index (`stratum` = valeur du fichier disque ou de `strate` du SOT).
- Entrée dont `local_path` n'existe pas sur disque → supprimer l'entrée de l'index (repairable `supprimer_entree_index`).
- Entrée active sans fichier d'identité sur disque et non dérogée → créer le REPO.yaml manquant (via strate-guard --fix ou index-drift-detector --repair), puis mettre à jour l'index.

### T7.3 — Appliquer les corrections dans stratum-index.json
Éditer `stratum-index.json` directement (lecture/écriture du JSON) pour chaque écart confirmé :
- Mettre à jour `stratum`, `version`, `conforme` des entrées concernées.
- Supprimer les entrées orphelines (local_path absent du disque).
- Recalculer `total_depots`, `conformes`, `non_conformes` (non_conformes doit être 0).
- Mettre à jour `generated_at_utc` (ISO-8601 UTC).

Règle : ne modifier que les entrées dont l'écart est confirmé par la détection. Ne pas toucher aux entrées déjà conformes (ex: DevTools déjà conforme).

### T7.4 — Re-valider (exit 0)
Relancer :
1. `python strate-guard.py --strict` → doit afficher "OK — tous les dépôts actifs ont stratum + version en racine" et exit 0.
2. `python index-drift-detector.py` (détection pure) → doit afficher "OK — aucune dérive" et exit 0.

Si exit non zéro, itérer sur T7.2–T7.4.

## Règles de gouvernance à respecter
- **Explicit Path Compliance** : utiliser les chemins absolus exacts fournis (pas de substitution par défaut).
- **Shell-Only / No Interactive** : invoquer les scripts Python via `python` (pas de `pwsh -File` interactif).
- **No double charge** : ne pas demander confirmation pour des cibles déjà désignées ; exécuter directement.
- **Zero manual proper name** : copier-coller les noms de dépôts/chemins depuis les fichiers sources (SOT, stratum-index.json) plutôt que de les retaper.
- **Filesystem proof over CLI negative** : vérifier l'existence des dossiers/fichiers d'identité par chemin filesystem avant de conclure à une absence.

## Preuves attendues à la fin
- Sortie de `strate-guard.py --strict` : exit 0, message OK.
- Sortie de `index-drift-detector.py` : exit 0, message "aucune dérive".
- `stratum-index.json` réécrit avec `non_conformes: 0` et `total_depots` cohérent avec le nombre d'entrées.

## Plan file
`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797225149027-vex-manifest-migration.md`
