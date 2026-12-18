# Plan — Relevé ENV2 complété : pivot CITIZENS réel + re-comptage statuts

## Contexte
Rapport ENV2 (registres + DB DAX) lu et annexé par Muse. Deux trous identifiés :
1. **Pivot CITIZENS réel** : le relevé précédent a scruté le dossier de strate `L3-CITIZENS` (remote `gerivdb/L4-TOOLS`), pas le repo `L3-CITIZENS\CITIZENS` dont l'HEAD ENV0 est `4ef1a9b0`. Même famille d'erreur que WAZAA au mauvais chemin.
2. **Re-comptage propre des statuts** : la colonne "modifié" était à 0 partout (fausse — SWARM.yaml modifié dans GOVERNANCE-HUB, WAZAA avait 3 modifiés prouvés en Phase C). Les totaux mélangeaient autre chose.

Autres corrections intégrées :
- 52 ≠ 50 : l'annexe exacte des 50 entrées SOT absentes de DAX n'a jamais été transmise. Le relevé a recalculé par `local_path` (incluant KRONOS et ENV3, présents dans DAX). Le chiffre fiable reste 50 par nom.
- DevTools : écart prouvé (HEAD local ≠ `origin/main`), mais **divergence non prouvée** — peut être une avance non poussée. Pas de fetch.
- Preuves DAX à manier avec prudence : NEXUS et REPO-STANDARDS à 929 git_proofs chacun (compteurs identiques, senteur d'import de masse), date max `REPLACE_TS` (littéral), 98,3 % recopiés du 14 déc sans recalcul. Hausse des preuves ≠ hausse de preuve vérifiée.

## Périmètre
Lecture seule ENV2. Aucun commit, aucun push, aucun fetch, aucun keyring/jeton/secret, aucun processus résident, aucune exposition réseau. Règle L20 : pas de `Get-ChildItem -Recurse` sur `D:\DO\WEB\`. DB DAX en mode `mode=ro` sur copie temporaire hors repo.

## Tâches

### T1 — Relever le pivot CITIZENS réel
- Chemin : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS`
- Relevés : branche, HEAD complet, origin URL (sans identifiant), `origin/<branche>` local connu, statut complet non tronqué (compteurs modifié / untracked / total), stash list (nombre et dates uniquement), worktrees list.
- Comparaison : HEAD ENV0 connu `4ef1a9b0`. Nommer l'écart : en retard, en avance, divergé, ou indéterminable sans fetch.
- Vérifier l'incohérence remote/strate : `CITIZENS` déclare-t-il `gerivdb/L4-TOOLS.git` ou `gerivdb/CITIZENS.git` ?

### T2 — Re-comptage propre des statuts GOVERNANCE-HUB et WAZAA
- GOVERNANCE-HUB (`D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB`) : statut `git --no-optional-locks status --porcelain=v2 --branch`, compter les fichiers modifiés (préfixe ` M`) et untrackés (préfixe `??`). Vérifier `SWARM.yaml` présent comme modifié.
- WAZAA (`D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA`) : même re-comptage. Vérifier les 3 modifiés prouvés en Phase C (`channels.index.yaml`, `subscriptions.yaml`, `topics.yaml`) + 7 non suivis.
- Rapport : colonnes propres (modifié / untracké / total), pas de mélange.

### T3 — Recaler le chiffre des entrées SOT absentes de DAX
- Reprendre l'annexe des 50 entrées (à demander à Muse si non disponible).
- Pour chaque entrée du local_path exact : existence, nature (repo autonome / sous-dossier / fichier hébergé / absent), `.git` propre ou hérité, HEAD si autonome, taille approx, identité `REPO.yaml` / `.repo-identity.yaml`.
- Chiffre fiable : 50 par nom. Ne pas inclure KRONOS et ENV3 (présents dans DAX).

### T4 — Apprécier les preuves DAX avec prudence
- Relever git_proofs par repo (top) avec la mise en garde : NEXUS et REPO-STANDARDS à 929 chacun peuvent résulter d'un import de masse.
- Noter la date max `REPLACE_TS` comme non interprétable.
- Recalculer le pourcentage de proofs sans skill ni citizen (affirmation 98,3 % à vérifier, pas à recopier).
- Comparer explicitement avec le tour du 14 déc : 143 repos, 1 123 entités, 2 535 proofs, 70 git_proofs, 70 WAL.

## Livrable attendu
Rapport unique structuré par tâche (T1–T4) avec tableaux, écarts avec le tour Muse, erreurs de méthode nommées, ce qui n'a pas été vérifié. Conclusion par couches, pas de verdict global. Gate fermée ensuite : aucune régénération de registre, aucun commit, aucun push sans GO explicite de Geri.

## Plan file
Ce plan est sauvegardé à `.kilo/plans/1797530373136-releve-env2-citoyens-statuts.md`.
