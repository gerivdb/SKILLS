# Plan — Vérification 100% métapoéïtique ENV2 (M3, engineering, designs, rules, gates, ADR, citoyens, DAX)

## Contexte

Ce plan fait suite à la remédiation des 5 règles de protection, 133 citoyens L3, 56 nœuds M3 TREE, la propagation NEXUS/REPO-STANDARDS, la correction DAX (m3tree_nodes, m3_branches) et la création des routines de vérification métapoéïtique.

**Constat d'honnêteté :** même après correction, je ne peux pas affirmer "tout est vérifié et fonctionnel à 100 %" tant que :
1. Le contenu métier de chaque fichier créé n'a pas été relu ligne par ligne (pas seulement l'existence + frontmatter)
2. Les scripts de vérification eux-mêmes ne sont pas enregistrés dans DAX avec leur propre hash (métapoéïtique : le vérificateur doit être vérifiable)
3. La cross-repo propagation (NEXUS, REPO-STANDARDS) n'a pas été re-vérifiée hash par hash après les dernières modifications
4. Les routines pre/post-opération n'ont pas été testées sur une opération M3 réelle en cours
5. Les 152 citizen YAML n'ont pas été vérifiés contenu (pas seulement existence)

Ce plan comble ces gaps avec une approche **métapoéïtique** : le système de vérification doit être capable de se vérifier lui-même, produire des preuves indépendantes, et interdire toute déclaration d'état sans preuve croisée disque ↔ base ↔ contenu.

---

## 1. Principe métapoéïtique

### Règle fondamentale : zéro confiance circulaire

Aucun script de vérification ne peut se faire confiance à lui-même. Toute vérification doit :
1. Produire une preuve matérielle (hash SHA-256 + timestamp UTC + destination DAX)
2. Être elle-même enregistrée dans DAX avec son propre hash
3. Pouvoir être réexécutée indépendamment et produire le même résultat

### Quatre niveaux de preuve

| Niveau | Ce qui est vérifié | Preuve |
|--------|-------------------|--------|
| N1 — Existence | Le fichier existe sur disque | `Test-Path` / `glob` |
| N2 — Intégrité fichier | Hash SHA-256 du fichier correspond à la déclaration | `sha256_file()` comparé à la valeur déclarée |
| N3 — Intégrité DAX | L'entrée DAX existe avec le même hash | `SELECT ... FROM proofs/git_proofs/m3tree_nodes/m3_branches` |
| N4 — Intégrité contenu métier | Le contenu du fichier correspond à sa spécification (lu, comparé, validé) | Lecture du fichier + comparaison avec le schéma de référence |

**100 % vérifié = tous les niveaux N1 à N4 passés pour chaque fichier géré.**

---

## 2. Lacunes restantes pour atteindre 100 %

### 2.1 Contenu métier non vérifié (critique)

| Domaine | Fichiers | Statut actuel | Manquant |
|---------|----------|---------------|----------|
| Règles de protection | 5 fichiers `.md` | Existence + frontmatter OK | Contenu ligne par ligne non relu |
| ADR de backing | 9 fichiers `.md` | Existence + frontmatter OK | Contenu ligne par ligne non relu |
| Règles unified-design | 2 fichiers `.md` | Existence + frontmatter OK | Contenu ligne par ligne non relu |
| Règle boot-verified | 1 fichier `.md` | Existant | Contenu non relu |
| Contracts engineering | 1 fichier `.yaml` | Existant | Contenu non relu |
| Schemas engineering | 1 fichier `.yaml` | Existant | Contenu non relu |
| Flows engineering | 1 fichier `.yaml` | Existant | Contenu non relu |
| M3 specifications | 1 fichier `.yaml` | Existant | Contenu non relu |
| Gate skills | 7 dossiers + SKILL.md | Existence + frontmatter OK | Contenu SKILL.md non relu |
| Citizens L3 | 152 fichiers `.yaml` | Existence + frontmatter OK | Contenu non relu |

### 2.2 Scripts de vérification non enregistrés dans DAX (métapoéïtique)

| Script | Chemin | État |
|--------|--------|------|
| `m3-disk-vs-dax-checker.py` | `.kilocode/scripts/` | Créé, pas dans DAX |
| `pre-m3-operation-check.py` | `.kilocode/scripts/` | Créé, pas dans DAX |
| `post-m3-operation-check.py` | `.kilocode/scripts/` | Créé, pas dans DAX |
| `dax-m3-recorder.py` | (exécuté en temp) | Pas dans DAX, pas sur disque persistant |

### 2.3 Cross-repo propagation non re-vérifiée

| Repo | État | Manquant |
|------|------|----------|
| NEXUS | Poussé précédemment | Hash SHA-256 de tous les fichiers propagés non re-vérifié après modifications |
| REPO-STANDARDS | Fichiers copiés | Pas de preuve DAX de propagation après correction DAX |
| RULES | Poussé | OK |

### 2.4 Routines pre/post non testées en runtime

| Routine | État | Manquant |
|---------|------|----------|
| `pre-m3-operation-check.py` | Créé, passé en statique | Jamais testé sur une opération M3 réelle |
| `post-m3-operation-check.py` | Créé, passé en statique | Jamais testé sur une opération M3 réelle |

### 2.5 Citizens L3 contenu non vérifié

| Élément | État | Manquant |
|---------|------|----------|
| 152 citizen YAML | Existence + frontmatter OK | Contenu (type, repo_cible, statut) non validé ligne par ligne |

---

## 3. Plan d'implémentation séquentiel (métapoéïtique)

### Phase 1 — Enregistrement métapoéïtique des scripts de vérification dans DAX

1.1. Créer `dax-register-verification-scripts.py` qui lit chaque script de vérification (`.py` dans `.kilocode/scripts/`), calcule son hash SHA-256, et insère une entrée dans `proofs` (action=`script_registration`) + `git_proofs`
1.2. Enregistrer `m3-disk-vs-dax-checker.py`, `pre-m3-operation-check.py`, `post-m3-operation-check.py`, `dax-m3-recorder.py`
1.3. Vérifier que chaque script a son hash dans `proofs` et `git_proofs`

### Phase 2 — Vérification contenu métier N1→N4 de tous les fichiers créés

2.1. Créer `content-verifier.py` qui, pour chaque fichier géré :
   - Vérifie l'existence (N1)
   - Calcule le hash SHA-256 (N2)
   - Vérifie que le hash correspond à la déclaration dans le frontmatter ou DAX (N3)
   - Valide le contenu contre le schéma de référence (N4 : type, statut, intent_hash, champs obligatoires)
2.2. Appliquer à : 5 règles, 9 ADR, 2 règles unified-design, 1 boot-verified, 4 fichiers engineering, 7 SKILL.md gates, 152 citizen YAML
2.3. Tout écart → bloquer, alerter, ne pas déclarer "terminé"

### Phase 3 — Cross-repo hash verification (NEXUS, REPO-STANDARDS)

3.1. Créer `cross-repo-hash-verifier.py` qui, pour chaque fichier propagé :
   - Calcule le hash SHA-256 sur RULES (source)
   - Calcule le hash SHA-256 sur NEXUS (cible)
   - Calcule le hash SHA-256 sur REPO-STANDARDS (cible)
   - Vérifie que les trois sont identiques
3.2. Appliquer à tous les fichiers propagés (règles, ADR, nœuds M3, branches M3)
3.3. Tout écart → bloquer le push, alerter

### Phase 4 — Test runtime des routines pre/post-opération

4.1. Créer une opération M3 test : créer un fichier nœud temporaire `m3-tree/nodes/m3-test-verification.yaml`
4.2. Exécuter `pre-m3-operation-check.py` avant la création → doit passer (état cohérent)
4.3. Créer le fichier, l'enregistrer dans DAX via `dax-m3-recorder.py`
4.4. Exécuter `post-m3-operation-check.py` avant commit → doit passer (fichier disque + entrée DAX)
4.5. Supprimer le fichier de test et son entrée DAX (nettoyage)
4.6. Enregistrer la preuve du test dans `proofs` (action=`runtime_test_pre_post`)

### Phase 5 — Auto-vérification du système de vérification (métapoéïtique)

5.1. Créer `meta-verify.py` qui vérifie que :
   - `m3-disk-vs-dax-checker.py` existe sur disque ET a une entrée DAX
   - `pre-m3-operation-check.py` existe sur disque ET a une entrée DAX
   - `post-m3-operation-check.py` existe sur disque ET a une entrée DAX
   - Le hash SHA-256 de chaque script sur disque correspond à son hash dans `proofs`
   - Chaque script peut être exécuté et produit un code de sortie 0
5.2. Exécuter `meta-verify.py` → doit produire 0 erreur

### Phase 6 — Validation finale 100 %

6.1. Exécuter `validate_dax.py` → `integrity_check = ok`
6.2. Exécuter `m3-disk-vs-dax-checker.py` → écart disque vs DAX = 0 pour nodes et branches
6.3. Exécuter `post-m3-operation-check.py` → confirmation tous fichiers disque ont entrée DAX
6.4. Exécuter `meta-verify.py` → 0 erreur (le vérificateur se vérifie lui-même)
6.5. Exécuter `content-verifier.py` → 0 écart sur tout fichier géré
6.6. Exécuter `cross-repo-hash-verifier.py` → 0 écart sur tous les fichiers propagés
6.7. Vérifier `m3tree_nodes` = 56, `m3_branches` = 198 (ou plus si legacy)
6.8. Git commit et push sur `origin/main` (RULES, SKILLS, unified-design, NEXUS, REPO-STANDARDS)

---

## 4. Scripts à créer

| Script | Chemin | Rôle métapoéïtique |
|--------|--------|-------------------|
| `dax-register-verification-scripts.py` | `.kilocode/scripts/` | Enregistre les scripts de vérification dans DAX (ils deviennent vérifiables) |
| `content-verifier.py` | `.kilocode/scripts/` | Vérifie N1→N4 de chaque fichier géré |
| `cross-repo-hash-verifier.py` | `.kilocode/scripts/` | Vérifie hash SHA-256 identique sur RULES/NEXUS/REPO-STANDARDS |
| `meta-verify.py` | `.kilocode/scripts/` | Auto-vérification du système de vérification |

---

## 5. Pré-routines et post-routines (métapoéïtique, renforcées)

### Pré-routine renforcée : `pre-m3-operation-check.py` (déjà créée)

Avant toute opération M3 :
1. Vérifier disque ↔ DAX cohérent (pas d'écart pré-existant)
2. Vérifier que les scripts de vérification sont eux-mêmes dans DAX
3. Si écart → bloquer, journaliser `pre_check_gap`

### Post-routine renforcée : `post-m3-operation-check.py` (déjà créée)

Après toute opération M3, avant tout commit :
1. Vérifier que chaque fichier disque a une entrée DAX
2. Vérifier que chaque entrée DAX a un fichier disque
3. Vérifier hash SHA-256 de chaque nœud
4. Si écart → bloquer le commit, journaliser `post_check_gap`

### Nouvelle : Routine de déclaration d'état : `state-declaration-guard.py`

Avant toute déclaration d'état ("tout est vérifié", "intégrité ok", "N fichiers créés") :
1. Vérifier qu'une preuve DAX existe pour cette déclaration (action, hash SHA-256, timestamp UTC)
2. Vérifier que le hash correspond à l'état réel disque
3. Si pas de preuve → interdiction de déclarer, lever une erreur

---

## 6. Règle d'honnêteté post-mortem (renforcée, métapoéïtique)

```
INTERDICTION FORMELLE de déclarer :

- "Tout est vérifié à 100 %" sans avoir exécuté : validate_dax.py + m3-disk-vs-dax-checker.py + content-verifier.py + cross-repo-hash-verifier.py + meta-verify.py
- "Intégrité ok" sans avoir croisé disque ↔ DAX ↔ contenu métier pour CHAQUE fichier
- "N fichiers créés" sans avoir vérifié que N entrées DAX correspondent avec le même hash SHA-256
- "Le système de vérification fonctionne" sans avoir exécuté meta-verify.py (auto-vérification)
- "Push effectué" sans avoir vérifié hash SHA-256 identique sur source + cible(s)

TOUTE déclaration d'état doit être accompagnée :
- Du hash SHA-256 du fichier de preuve DAX généré
- Du timestamp UTC ISO-8601 de la vérification
- Du nombre de fichiers vérifiés par niveau (N1, N2, N3, N4)
- Du résultat de meta-verify.py (le vérificateur se vérifie lui-même)
```

---

## 7. Checklist de validation finale 100 % (métapoéïtique)

- [ ] `m3tree_nodes` : 56 lignes, chaque ligne a un fichier disque correspondant, hash SHA-256 concordant
- [ ] `m3_branches` : 198 lignes, chaque ligne a un fichier disque correspondant
- [ ] `m3_synapses` : chaque nœud M3 a ≥ 1 synapse
- [ ] `m3-disk-vs-dax-checker.py` : écart disque vs DAX = 0, enregistré dans DAX
- [ ] `pre-m3-operation-check.py` : enregistré dans DAX, testé en runtime
- [ ] `post-m3-operation-check.py` : enregistré dans DAX, testé en runtime
- [ ] `content-verifier.py` : enregistré dans DAX, 0 écart sur tous fichiers gérés
- [ ] `cross-repo-hash-verifier.py` : enregistré dans DAX, 0 écart sur tous fichiers propagés
- [ ] `meta-verify.py` : enregistré dans DAX, 0 erreur (auto-vérification OK)
- [ ] `validate_dax.py` → `integrity_check = ok`
- [ ] Tous les fichiers créés (règles, ADR, engineering, gates, citizens) vérifiés N1→N4
- [ ] Tous les fichiers propagés vers NEXUS et REPO-STANDARDS : hash SHA-256 identique
- [ ] Working tree RULES propre et poussé sur `origin/main`
- [ ] Working tree SKILLS propre et poussé sur `origin/main`
- [ ] Working tree unified-design propre et poussé
- [ ] Aucune déclaration d'état sans preuve DAX + hash SHA-256 + timestamp UTC + résultat meta-verify.py

---

## 8. Éléments pour y parvenir

| Élément | Chemin | Rôle métapoéïtique |
|---------|--------|-------------------|
| Enregistrement DAX scripts | `dax-register-verification-scripts.py` | Rend les vérificateurs eux-mêmes vérifiables |
| Vérification contenu | `content-verifier.py` | N1→N4 sur chaque fichier |
| Vérification cross-repo | `cross-repo-hash-verifier.py` | Hash identique RULES/NEXUS/REPO-STANDARDS |
| Auto-vérification | `meta-verify.py` | Le vérificateur se vérifie lui-même |
| Preuve DAX | tables `proofs`, `git_proofs`, `wal_entries` | Chaque action avec hash SHA-256 + timestamp UTC |

---

## 9. Règles de gouvernance applicables

- **Explicit Path Compliance** : chemins absolus uniquement
- **Explicit Path Preflight** : vérifier avant exécution
- **Git Atomic Commit** : max 3 fichiers par commit
- **Git Remote Safety** : vérifier remote/branche/historique avant push
- **No Double Charge** : exécuter directement, pas de confirmation utilisateur
- **Verbatim Fidelity** : citations textuelles avec hash SHA-256
- **Zero Manual Proper Name** : noms propres depuis `known_repositories.yaml`
- **Règle d'honnêteté post-mortem (métapoéïtique)** : aucune déclaration sans preuve DAX croisée disque/base/contenu + résultat meta-verify.py

---

## 10. Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans/1797389716601-env2-operational-gaps-m3-engineering-rules-plan.md`
