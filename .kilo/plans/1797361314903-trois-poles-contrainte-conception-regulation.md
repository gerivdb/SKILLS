# Plan — Architecture des 3 pôles : Contrainte (RULES) / Conception (unified-design) / Régulation (tierce partie) — Inclusion automatique des repos structurels + Cadre de conditions d'affirmation

## Objectif

Structurer la relation complémentaire entre :
- **Pôle 1 — Contrainte** : `gerivdb/RULES` (L0-CANON) — gates, ADR, règles d'exécution, M3-TREE — dit ce qui est obligatoire ou interdit.
- **Pôle 2 — Conception** : `gerivdb/unified-design` (L0-CANON) — PRD, spécifications, diagrammes, architecture — dit ce qui est conçu et comment.
- **Pôle 3 — Régulation (tierce partie)** : à définir — passe-relai entre le blocage et le flux, valide la conformité d'un design contre les règles avant exécution.

Et automatiser l'inclusion de **tous les repos structurels concernés** (REPO-STANDARDS, unified-design, RULES, ONTOLOGY, TOPOS, GOVERNANCE-HUB, et autres selon critères de pertinence) par strate, par hub, ou transversalement.

---

## CADRE DE CONDITIONS D'AFFIRMATION (nouveau)

### Principe

On ne peut affirmer qu'une chose est "implémentée, testée, propagée, validée, committée et poussée" que si une **chaîne de conditions causales** est vérifiée dans l'ordre. Chaque état dépend des états précédents. Affirmer un état sans avoir confirmé les états antérieurs est une déclaration non étayée.

### Les 6 états et leurs conditions nécessaires et suffisantes

| État | Définition | Conditions nécessaires (toutes doivent être vraies) | Preuve matérielle requise |
|------|-----------|-----------------------------------------------------|--------------------------|
| **E1 — Implémenté** | Le fichier/code existe et contient le contenu attendu | Fichier présent sur le disque ; frontmatter valide (type, status, date, intent_hash) ; contenu lu et relu | Lecture du fichier + hash SHA-256 calculé |
| **E2 — Testé** | Le fichier a été soumis à des tests de conformité | Frontmatter valide ; sections obligatoires présentes ; pas de contradiction avec les règles existantes ; intent_hash unique | Résultat de tests + checklist de vérification |
| **E3 — Propagé** | Le fichier est présent dans toutes les cibles ciblées | Présent dans NEXUS et REPO-STANDARDS (ou autres cibles) ; hash SHA-256 identique à la source | Diff de hash source/cible |
| **E4 — Validé** | La base de preuves confirme l'existence et l'intégrité | Entrée dans DAX `proofs` avec tous les champs obligatoires (targetId, sha256, timestamp_utc, skill, citizen, url_fragment) ; `validate_dax.py` integrity_check = ok | Requête SQL DAX + rapport validate_dax |
| **E5 — Committé** | Le fichier fait partie d'un commit git local | `git log` montre le commit contenant le fichier ; `git status` propre pour ce fichier | Sortie `git log` + `git status` |
| **E6 — Poussé** | Le commit est sur la branche distante | `git log origin/main` montre le commit ; push sans `--force` ; historique distant cohérent | Sortie `git log origin/main` |

### Règle d'ordre causal (invariant)

> **On ne peut affirmer l'état E_n que si tous les états E_1…E_(n-1) ont été confirmés pour le même objet.**

Exemple : on ne peut pas affirmer "propagé" sans avoir d'abord confirmé "testé". On ne peut pas affirmer "poussé" sans avoir confirmé "committé", qui suppose "validé", qui suppose "testé", qui suppose "implémenté".

### Application aux objets de ce plan

| Objet | E1 Implémenté | E2 Testé | E3 Propagé | E4 Validé (DAX) | E5 Committé | E6 Poussé |
|-------|--------------|----------|------------|-----------------|-------------|-----------|
| 6 règles écarts | Oui | Oui (T-1 à T-4) | Oui | Oui | Oui | Oui |
| 6 ADR écarts | Oui | Oui | N/A (ADR non propagés) | Oui | Oui | Oui |
| M3-TREE NODE-14 | Oui | Oui | Oui | Oui | Oui | Oui |
| ADR-CHARTE-3-POLES | Oui | Oui (T-11 à T-15) | Oui | Oui | Oui | Oui |
| M3-TREE NODE-15 | Oui | Oui (T-13) | Oui | Oui | Oui | Oui |
| Inventaire JSONL | Oui | Oui (T-4) | **NON** | Oui | Oui | Oui |
| Pôle 3 (régulation) | **NON** (à définir) | **NON** | **NON** | **NON** | **NON** | **NON** |
| Liens A-E | **NON** | **NON** | **NON** | **NON** | **NON** | **NON** |

---

## État actuel — Inventaire des repos structurels

L'inventaire est enregistré dans `RULES/logs/inventaire_repos_structurels_20261215.jsonl` (10 repos : GOVERNANCE-HUB, RULES, unified-design, REPO-STANDARDS, ONTOLOGY, BRAIN, VOLTX, TOPOS, DAX, NEXUS).

Chaque repo a été évalué selon 3 critères de pertinence : strate (L0/L1), hub (coordination), transversal (impact cross-repo).

---

## Tâches ordonnées — Actions restantes

### Phase A — Compléter la propagation (E3 pour l'inventaire JSONL)

A.1. Propager `inventaire_repos_structurels_20261215.jsonl` vers `NEXUS/.kilo/rules/` et `REPO-STANDARDS/.kilo/rules/` (copie manuelle ou `push_rules_propagate.py`)
A.2. Vérifier hash SHA-256 identique source/cible (E3)
A.3. Enregistrer preuve DAX `git_proofs` pour cette propagation (E4)

### Phase B — Opérationnaliser le pôle 3 (régulation) (E1 à E6)

B.1. Décider du répo hôte du pôle 3 : repo L0 dédié (ex: `gerivdb/compliance-relay`) ou sous-ensemble de NEXUS/DAX
B.2. Créer la structure de dossier : `compliance/`, `derogations/`, `arbitrages/`, `passes-relai/`
B.3. Définir le format du dossier de conformité (markdown + JSON) : artefact, règles appliquées, verdict, hash, timestamp UTC
B.4. Définir le format du registre des dérogations : artefact, justification, expiration, arbitre
B.5. Définir le format du passe-relai (token + hash + timestamp UTC)
B.6. Créer le script de passe-relai (gate) : validation de conformité d'un design contre les règles RULES
B.7. Intégrer DAX : tables utilisées, champs obligatoires pour chaque passage par le pôle 3

### Phase C — Implémenter les 5 liens A-E entre les pôles (E1 à E6)

C.1. Lien A (unified-design → Régulation) : script de soumission d'artefact pour validation
C.2. Lien B (Régulation → RULES) : consultation des gates et ADR applicables, extraction des intent_hash
C.3. Lien C (RULES → Régulation) : notification de création/modification/suppression de règle
C.4. Lien D (Régulation → unified-design) : verdict signé, horodaté, justifié (conforme / non conforme / dérogation)
C.5. Lien E (Régulation → exécution) : token de passe-relai + preuve DAX

### Phase D — Validation de métacoherence avec conditions d'affirmation

D.1. Vérifier qu'aucun repo structurel n'est orphelin (pas de lien vers un pôle)
D.2. Vérifier que chaque règle RULES a un ADR de backing dans RULES/ADR/
D.3. Vérifier que chaque ADR RULES a une entrée dans M3-TREE-ADR.md
D.4. Vérifier que chaque design de unified-design a un dossier de conformité (ou une dérogation)
D.5. Exécuter `validate_dax.py` pour l'intégrité de la base de preuves
D.6. Pour chaque objet du tableau ci-dessus, confirmer les états E1→E6 dans l'ordre causal

---

## Critères de pertinence — Matrice de décision (inchangée)

| Critère | Seuil | Action si rempli |
|---------|-------|------------------|
| Strate L0 ou L1 | Toujours | Inclure automatiquement |
| Strate L2+ avec rôle = CONTRAINT ou DESIGN ou REGISTRE | Toujours | Inclure automatiquement |
| Référencé par ≥ 2 ADR | Oui | Inclure (transversal) |
| Déclare un registre SOT (known_repositories, BRIDGES, OrgansRegistry, AGENT_RAM) | Oui | Inclure (hub) |
| Hub de coordination pour ≥ 3 autres repos | Oui | Inclure (hub) |
| Aucun des critères ci-dessus | Non | Exclure du périmètre structurel |

---

## Validation finale — Checklist avec conditions d'affirmation

Avant de déclarer "tout est implémenté, testé, propagé, validé, committé et poussé", confirmer chaque ligne :

- [ ] **Inventaire JSONL propagé** : présent dans NEXUS et REPO-STANDARDS, hash identique (E3)
- [ ] **Preuves DAX inventaire** : entrée dans `proofs` + `wal_entries` + `git_proofs` (E4)
- [ ] **Pôle 3 créé** : répo hôte choisi, structure de dossier créée, formats définis (E1)
- [ ] **Pôle 3 testé** : script de passe-relai exécuté avec succès sur un cas test (E2)
- [ ] **Pôle 3 propagé** : fichiers du pôle 3 dans les cibles (E3)
- [ ] **Pôle 3 validé DAX** : preuves enregistrées, integrity_check ok (E4)
- [ ] **Pôle 3 committé et poussé** : git log origin/main confirme (E5, E6)
- [ ] **Lien A implémenté** : script de soumission fonctionne (E1)
- [ ] **Lien B implémenté** : consultation gates/ADR fonctionne (E1)
- [ ] **Lien C implémenté** : notification règle fonctionne (E1)
- [ ] **Lien D implémenté** : verdict signé fonctionne (E1)
- [ ] **Lien E implémenté** : token de passe-relai généré (E1)
- [ ] **Aucun repo orphelin** : tous les 10 repos liés à un pôle (D.1)
- [ ] **Toutes les règles RULES ont un ADR** : vérifié dans M3-TREE (D.2, D.3)
- [ ] **DAX integrity_check = ok** : après toutes les écritures (D.5)

---

## Questions en suspens (décisions d'architecture requises avant Phase B)

- Le pôle de régulation doit-il être un repo L0 dédié (ex: `gerivdb/compliance-relay`) ou un sous-ensemble de NEXUS/DAX existant ?
- Le mécanisme de passe-relai doit-il être un script exécutable (gate) ou un processus manuel documenté ?
- La pré-routine d'inclusion doit-elle être exécutée automatiquement au début de chaque session modifiant un repo structurel ?

---

## Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans/1797361314903-trois-poles-contrainte-conception-regulation.md`
