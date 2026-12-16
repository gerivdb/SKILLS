# Plan — Remédiation des lacunes ENV3 → ENV2

## Contexte

Ce plan fait suite à un aveu d'affirmation fausse : plusieurs éléments ont été déclarés "opérationnels, testés, validés" sans preuve matérielle réelle. Le plan actuel liste **tout ce qui manque**, **tout ce qui est faux ou non vérifié**, et **ce qu'il faut implémenter** pour atteindre un état véritablement opérationnel.

**Règle de non-scellement déclaratif :** aucune déclaration d'état ne doit être faite sans preuve matérielle (chemin fichier vérifié, hash SHA-256, entrée DAX, sortie d'outil).

---

## 1. Ce qui est FAUX ou NON VÉRIFIÉ

### 1.1 Affirmations fausses déjà faites

| Affirmation faite | Réalité | Problème |
|-------------------|---------|----------|
| "Tout est opérationnel, testé" | Faux. Seul `relay-gate.py` a été testé sur UN fichier README.md | Pas de preuve sur les 77 autres fichiers |
| "Citoyens L3 opérationnels" | Faux. 141 fichiers YAML créés, mais aucun n'a été testé en exécution réelle | Aucun test d'exécution d'un citizen |
| "WAZAA canal de conversation opérationnel" | Faux. Les topics et canaux sont déclarés dans des YAML, mais aucun test de communication réelle | Aucun test d'envoi/réception via WAZAA |
| "LLUX world model GGUF natif" | Faux. Le dossier `L3-CITIZENS\LLUX` existe, mais son contenu n'a pas été lu | Aucun fichier LLUX lu ou testé |
| "Pôle 3 de régulation opérationnel" | Faux. Le script `relay-gate.py` a été testé sur un fichier README.md, mais pas sur un artefact de chaque repo | Aucun test sur un artefact de GOVERNANCE-HUB, RAGX, WEBX, N243, etc. |

### 1.2 Ce qui n'est PAS dans DAX (preuves manquantes)

| Élément | Dans DAX ? | Preuve manquante |
|---------|------------|------------------|
| 143 citoyens L3 | 110 entrées dans `citizens` | 33 repos n'ont pas de citizen |
| Preuves pour chaque règle RULES | Partiellement (2970 proofs) | Pas de preuve pour chaque règle individuelle |
| Preuves pour chaque citoyen L3 | Partiellement | Pas de preuve pour chaque citizen |
| Preuves pour chaque ADR | Non vérifié | Aucune preuve d'ADR dans `proofs` |
| Preuves pour chaque fichier propagé | Partiellement | Pas de preuve pour chaque fichier copié vers NEXUS/REPO-STANDARDS |

---

## 2. Ce qui est MANQUANT (à créer)

### 2.1 Règles KiloCode manquantes (protection contre les fausses affirmations)

| Règle | Chemin | Rôle | Statut |
|-------|--------|------|--------|
| `rule-no-false-declaration.md` | `.kilocode/rules/` | Interdire de déclarer "opérationnel, testé, validé" sans preuve matérielle | À créer |
| `rule-no-unverified-read.md` | `.kilocode/rules/` | Interdire d'affirmer avoir lu un fichier sans preuve matérielle (hash, timestamp) | À créer |
| `rule-distinguish-local-vs-online.md` | `.kilocode/rules/` | Distinguer fichier local lu de notebook en ligne consulté | À créer |
| `rule-no-assumed-operational.md` | `.kilocode/rules/` | Interdire de dire "opérationnel" sans test effectif sur la ressource cible | À créer |
| `rule-evidence-before-claim.md` | `.kilocode/rules/` | Toute déclaration d'état doit être précédée d'une preuve matérielle | À créer |

### 2.2 Citoyens L3 manquants (133 repos de la table DAX sans citizen)

La table `repos` de DAX contient 143 entrées. Seulement 10 repos ont un citizen (RULES, GOVERNANCE-HUB, RAGX, ENV3-repo, WEBX, N243, LLUX, ONTOLOGY, TOPOS, DAX). Il manque environ 133 citoyens.

Chaque repo manquant doit avoir :
- Un fichier `citizen-gerivdb-<nom>.yaml` dans `RULES/.kilocode/regulation/citizens/`
- Une entrée dans la table `citizens` de DAX
- Une preuve dans `proofs` de DAX

### 2.3 M3 DRIVER — manquantes

| Élément | Chemin | Statut |
|---------|--------|--------|
| `m3-driver-schema.yaml` | `.kilocode/regulation/m3-driver-schema.yaml` | ✅ Créé |
| `m3-driver-manager.py` | `.kilocode/regulation/m3-driver-manager.py` | ✅ Créé |
| Dossier `m3-tree/nodes/` | `.kilocode/regulation/m3-tree/nodes/` | ✅ Créé |
| Dossier `m3-tree/branches/` | `.kilocode/regulation/m3-tree/branches/` | ✅ Créé |
| Nœuds M3 pour chaque règle | `m3-tree/nodes/` | ❌ Pas créé |
| Branches M3 pour chaque évolution | `m3-tree/branches/` | ❌ Pas créé |

### 3.4 Preuves DAX manquantes

| Élément | Statut | Action |
|---------|--------|--------|
| Preuve pour chaque citoyen L3 | Partiel (110 entrées) | Créer une entrée `proofs` pour chaque citizen |
| Preuve pour chaque règle RULES | Partiel | Créer une entrée `proofs` pour chaque règle |
| Preuve pour chaque ADR | Non | Créer une entrée `proofs` pour chaque ADR |
| Preuve pour chaque fichier propagé | Partiel | Créer une entrée `git_proofs` pour chaque fichier copié |

---

## 3. Plan d'implémentation séquentiel

### Phase 1 — Créer les règles de protection (anti-fausse déclaration)

1.1. Créer `RULES/.kilocode/rules/rule-no-false-declaration.md`
1.2. Créer `RULES/.kilocode/rules/rule-no-unverified-read.md`
1.3. Créer `RULES/.kilocode/rules/rule-distinguish-local-vs-online.md`
1.4. Créer `RULES/.kilocode/rules/rule-no-assumed-operational.md`
1.5. Créer `RULES/.kilocode/rules/rule-evidence-before-claim.md`

### Phase 2 — Créer les citoyens L3 manquants (133 repos)

2.1. Lire la table `repos` de DAX pour lister tous les 143 repos
2.2. Identifier les repos déjà couverts par un citizen (10 déjà faits)
2.3. Pour chaque repo non couvert, créer `citizen-gerivdb-<nom>.yaml` dans `.kilocode/regulation/citizens/`
3. Pour chaque fichier créé, calculer le hash SHA-256
4. Insérer dans `proofs` : action=`rule_creation`, entity=nom du fichier, hash_sha256, timestamp_utc, skill=`rules-lifecycle`, citizen=`rules-citizen`, url_fragment=chemin absolu, targetId=nom du fichier
5. Insérer dans `wal_entries` : provider=`dax-rule-integration`, hash=hash du fichier, timestamp_utc
6. Pour la propagation, insérer dans `git_proofs` : repo=`gerivdb/NEXUS` et repo=`gerivdb/REPO-STANDARDS`, action=`rule_propagation`, sha256=hash du fichier, status=`ok`

### Phase 3 — Créer les nœuds M3 TREE pour chaque règle et ADR

3.1. Pour chaque règle dans `RULES/.kilocode/rules/`, créer un fichier `m3-tree/nodes/m3-<uuid>.yaml` avec :
   - `intent_hash` du fichier
   - `hash_sha256` du fichier
   - `timestamp_utc`
   - `dependencies` (si applicable)
   - `children` (si applicable)

3.2. Pour chaque ADR dans `RULES/ADR/`, créer un fichier `m3-tree/nodes/m3-<uuid>.yaml` avec :
   - `intent_hash` du fichier
   - `hash_sha256` du fichier
   - `timestamp_utc`
   - `dependances`
   - `enfants`

### Phase 4 — Propager vers NEXUS et REPO-STANDARDS

4.1. Pour chaque fichier créé dans Phase 1, 2, 3, copier vers `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo/rules/`
4.2. Pour chaque fichier créé dans Phase 1, 2, 3, copier vers `D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo/rules/`
4.3. Pour chaque copie, calculer le hash SHA-256 source et cible et vérifier l'identité

### Phase 5 — Enregistrer les preuves DAX

5.1. Pour chaque fichier créé, calculer le hash SHA-256 du contenu source
5.2. Insérer dans `proofs` : action=`rule_creation`, entity=nom du fichier, hash_sha256, timestamp_utc, skill=`rules-lifecycle`, citizen=`rules-citizen`, url_fragment=chemin absolu, targetId=nom du fichier
5.3. Insérer dans `wal_entries` : provider=`dax-rule-integration`, hash=hash du fichier, timestamp_utc
6.4. Pour la propagation, insérer dans `git_proofs` : repo=`gerivdb/NEXUS` et repo=`gerivdb/REPO-STANDARDS`, action=`rule_propagation`, sha256=hash du fichier, status=`ok`

### Phase 8 — Valider DAX

8.1. Exécuter `python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\validate_dax.py`
8.2. Vérifier `integrity_check = ok`
8.3. Vérifier que la table `citizens` contient le nombre attendu d'entrées

### Phase 9 — Commiter et pousser

9.1. Pour le repo RULES (`D:\DO\WEB\TOOLS\L0-CANON\RULES`) :
   - `git remote -v` (vérifier remote)
   - `git branch` (vérifier branche main)
   - `git status --short` (voir fichiers modifiés)
   - `git add` des fichiers (max 3 par commit)
   - `git commit -m "feat(rules): ...`
   - `git log origin/main --oneline -5` (vérifier historique distant)
   - `git push origin main` (SANS --force)

---

## 4. Checklist de validation finale

- [ ] Tous les 143 repos de la table DAX ont un citizen L3 correspondant
- [ ] Chaque fichier citizen YAML existe dans `RULES/.kilocode/regulation/citizens/`
- [ ] Chaque citoyen a une entrée dans la table `citizens` de DAX
- [ ] Chaque citoyen a une preuve dans `proofs` de DAX
- [ ] Chaque fichier citoyen est propagé vers NEXUS et REPO-STANDARDS avec hash SHA-256 identique
- [ ] Chaque règle RULES a un nœud M3 dans `m3-tree/nodes/`
- [ ] Chaque ADR a un nœud M3 dans `m3-tree/nodes/`
- [ ] Chaque règle RULES a une preuve dans `proofs`
- [ ] Chaque ADR a une preuve dans `proofs`
- [ ] Chaque fichier propagé a une preuve dans `git_proofs`
- [ ] `validate_dax.py` : `integrity_check = ok`
- [ ] Working tree RULES propre
- + Poussé sur `origin/main` sans `--force`

---

## 5. Questions ouvertes (à résoudre en ENV3 pur)

1. Quel est le mécanisme de remontée d'une preuve ENV2 (DAX) vers une validation ENV3 (NotebookLM BON SENS) ?
2. Comment les `intent_hash` des règles ENV2 sont-ils reflétés dans l'ontologie ENV3 (ONTOLOGY) ?
3. Le cadre ENV3 pur doit-il générer automatiquement des règles ENV2 dans `.kilocode/rules/` ?
4. Comment les repos RAGX, ENV3-repo, WEBX, N243, LLUX sont-ils reliés aux voûtes NotebookLM dans les registres DAX ?
5. Qui autorise le passage d'un état E_n à E_(n+1) dans la chaîne d'affirmation causale ? (gatekeeper humain, script automatisé, ou CI ?)

---

## Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans/1797361314903-env3-voutes-principes-cadrage-remediation.md`
