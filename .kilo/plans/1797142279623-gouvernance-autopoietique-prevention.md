# Plan — Gouvernance métapoïétique : prévention, auto-apprentissage et résilience des dérives d'identité

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797142279623-gouvernance-autopoietique-prevention.md`
**Date** : 2026-12-13
**Statut** : Prêt pour implémentation (agent Act)
**Vision** : version future — métapoïétique, intégrée, résiliente (le système conçoit ses propres règles de prévention, s'auto-teste, s'auto-documente et rollbacke)

---

## 1. Diagnostic — pourquoi on « subit » encore

L'infrastructure actuelle (strate-guard, index-drift-detector, identity-sync-citizen, stratum-guard-citizen) est **réactive et périodique** :

- `strate-guard` est lancé manuellement ou par un daemon toutes les 300 s ; il détecte mais n'empêche pas la création d'un fichier d'identité non conforme au moment de l'écriture.
- `index-drift-detector --repair` corrige additivement mais n'est déclenché que sur demande ou par le daemon stratum-guard.
- Il n'existe aucun **garde-fou pré-mutation** : rien ne bloque l'écriture d'un `REPO.yaml` avec `stratum: L999` ou `repo: {dict}` au moment du `write`/`edit`.
- Il n'existe aucun **registre de cohérence tripartite** forçant disque ↔ index ↔ vex à rester synchronisés avec un hash de cohérence vérifiable.
- Il n'existe aucun **moteur d'analyse des dérives récurrentes** qui tirerait des règles de prévention des erreurs répétées (ex: `status: ACTIVE` au lieu de `active`, `stratum: L0` au lieu de `L0-CANON`).
- Aucune **auto-application récursive** : le système ne s'applique pas à lui-même (les nouvelles strates, schémas et règles ne se mettent pas à jour d'elles-mêmes).

**Verdict** : il ne manque pas seulement des skills. Il manque une **architecture de gouvernance métapoïétique** complète (engine de prévention, citizens résidents push-based, primitives de cohérence cryptographique, moteur d'auto-apprentissage des règles, sandbox de validation, tableau de bord de santé, auto-enregistrement VEX). L'objectif est de ne plus subir les dérives, mais de les prévenir, les anticiper et les corriger automatiquement.

---

## 2. Architecture cible — 7 couches métapoïétiques

| Couche | Rôle | Type d'élément | Exemple |
|--------|------|----------------|---------|
| **C0 — Primitives de cohérence cryptographique** | Source de vérité unique, hash de cohérence tripartite signé, enums canoniques, versioning des règles | M3 primitives JSON/YAML | `coherence-tripartite.json`, `drift-patterns-registry.yaml`, `prevention-rules.json` |
| **C1 — Garde-fou pré-mutation** | Bloque toute écriture/édition de fichier d'identité non conforme avant qu'elle touche le disque | Manager / pre-commit hook | `pre-mutation-identity-gate` (skill + .githooks) |
| **C2 — Détecteur push-based** | Détection immédiate (watch) dès qu'un fichier d'identité change, réaction < 10 s | Citizen VEX résident | `identity-sync-citizen` renforcé (watchdog/polling court) |
| **C3 — Réparateur autopoïétique** | Correction automatique immédiate après dérive, régénération index + vex, rollback possible | Citizen + skill | `index-drift-detector --repair` invoqué par C2 |
| **C4 — Moteur d'analyse des dérives** | Analyse les dérives récurrentes, en tire des règles de prévention, met à jour schémas/citoyens | Engine / Agent de pensée | `drift-pattern-analyzer` + `prevention-rule-generator` |
| **C5 — Couche de méta-réflexion (M5)** | Auto-test des règles avant activation, auto-documentation vivante, versioning + rollback des règles | Engine métapoïétique | `prevention-rule-tester`, `auto-doc-generator`, `rule-version-manager` |
| **C6 — Cohérence cryptographique (M6)** | Hash signé de cohérence tripartite, ancre de vérité stockée dans vex.yaml et stratum-index.json | Primitive + validation | `coherence-tripartite.json` avec hash signé, ancre dans vex.yaml |
| **C7 — Signalement et tableau de bord (M7)** | Rapport de santé, métriques de dérives évitées/corrigées, alertes proactives sur dérives répétées | Primitive + citizen d'alerte | `governance-health.json`, `ISSUES/` |

Flux métapoïétique fermé et récursif :
```
Mutation fichier identité → C1 bloque ou autorise (selon règles C5)
→ si autorisé/modifié : C2 détecte (push < 10 s)
→ C3 répare + régénère index + met à jour vex (+ hash C6)
→ C4 enregistre le pattern de dérive dans le registre C0
→ C5 teste la règle de prévention générée sur échantillon (sandbox)
→ si valide : C1 l'intègre ; si faux positif : rejetée + rollback
→ C6 vérifie l'ancre de cohérence ; si écart : alerte
→ C7 métriques mises à jour ; si dérive répétée > N : alerte ISSUES
→ Le système a « appris » : la même dérive est désormais bloquée par C1 avant écriture
```

---

## 3. Éléments à créer / renforcer

### Primitives (C0, C6) — nouveaux fichiers SOT

| Élément | Chemin cible | Rôle |
|---------|-------------|------|
| `coherence-tripartite.json` | `L0-CANON/GOVERNANCE-HUB/sot/coherence-tripartite.json` | Hash de cohérence disque↔index↔vex signé, version du contrat, timestamp UTC, ancre de vérité |
| `drift-patterns-registry.yaml` | `L0-CANON/GOVERNANCE-HUB/sot/drift-patterns-registry.yaml` | Registre des dérives récurrentes (pattern, cause, règle de prévention, skill concerné, compteur de répétitions) |
| `prevention-rules.json` | `L0-CANON/GOVERNANCE-HUB/sot/prevention-rules.json` | Règles de prévention versionnées (champ `version`, `status: candidate|active|rejected|rolled-back`, historique) |
| `governance-health.json` | `L0-CANON/GOVERNANCE-HUB/sot/governance-health.json` | Rapport de santé : dérives détectées/corrigees/evitees, temps moyen de détection, faux positifs, règles actives, sante_globale |

### Skills (C1, C3, C4, C5)

| Élément | Chemin cible | Rôle |
|---------|-------------|------|
| `pre-mutation-identity-gate` | `L4-TOOLS/SKILLS/native/gericode/pre-mutation-identity-gate/` | Skill CLI : `gate <fichier>` valide contre P1/P2 + règles C5 actives ; exit 1 = blocage |
| `drift-pattern-analyzer` | `L4-TOOLS/SKILLS/native/gericode/drift-pattern-analyzer/` | Skill : analyse les rapports d'index-drift-detector, extrait les patterns récurrents, alimente `drift-patterns-registry.yaml` |
| `prevention-rule-generator` | `L4-TOOLS/SKILLS/native/gericode/prevention-rule-generator/` | Skill : génère `prevention-rules.json` à partir du registre de dérives |
| `prevention-rule-tester` | `L4-TOOLS/SKILLS/native/gericode/prevention-rule-tester/` | Skill : teste une règle proposée sur échantillon de fichiers d'identité connus conformes ; rejette si faux positif |
| `auto-doc-generator` | `L4-TOOLS/SKILLS/native/gericode/auto-doc-generator/` | Skill : quand `strata-enum.json` évolue, régénère partiellement schéma P2, citoyens et règles |
| `rule-version-manager` | `L4-TOOLS/SKILLS/native/gericode/rule-version-manager/` | Skill : gère versioning + rollback des règles de prévention |

### Citizens VEX (C2, C3, C4, C7 résidents)

| Élément | Chemin cible | Rôle |
|---------|-------------|------|
| `identity-sync-citizen` (renforcé) | `L3-CITIZENS/VEX/citizens/identity-sync-citizen/` | Watch push-based (polling 10 s ou watchdog) sur `REPO.yaml` / `.repo-identity.yaml` ; déclenche `index-drift-detector --repair` immédiatement ; auto-enregistrement dans `vex.yaml` |
| `drift-analyzer-citizen` | `L3-CITIZENS/VEX/citizens/drift-analyzer-citizen/` | Citizen périodique (ex: 3600 s) lance `drift-pattern-analyzer` + `prevention-rule-generator` + `prevention-rule-tester`, met à jour `vex.yaml` si nouveau skill requis |
| `governance-health-citizen` | `L3-CITIZENS/VEX/citizens/governance-health-citizen/` | Citizen périodique génère `governance-health.json` et lève une alerte `ISSUES/` si dérive répétée > N |

### Intégration pré-commit / pre-push (C1)

- `.githooks/pre-commit` : invoque `pre-mutation-identity-gate gate <fichier>` pour tout fichier `REPO.yaml` / `.repo-identity.yaml` modifié ; bloque le commit si non conforme.
- `.githooks/pre-push` : même vérification sur l'ensemble des fichiers d'identité du dépôt.

---

## 4. Ordre d'implémentation (séquentiel)

| Phase | Élément | Couche | Dépendance | Critère de validation |
|-------|---------|--------|------------|-----------------------|
| 0 | `coherence-tripartite.json` | C0 / C6 | P1, P2 | JSON valide, hash calculé, ancre de vérité |
| 1 | `drift-patterns-registry.yaml` | C0 | — | Fichier créé, vide initial |
| 2 | `prevention-rules.json` | C0 | — | JSON valide, vide initial, versioning |
| 3 | `governance-health.json` | C7 | — | JSON valide, vide initial |
| 4 | `pre-mutation-identity-gate` (skill + CLI `gate`) | C1 | P1, P2, C0 | `gate <conforme>` → exit 0 ; `gate <non conforme>` → exit 1 |
| 5 | `.githooks/pre-commit` + `pre-push` | C1 | S4 | Commit `stratum: L999` rejeté (exit 1) |
| 6 | `identity-sync-citizen` renforcé (watchdog) | C2 | S2 | Détection < 10 s, auto-enregistrement vex.yaml |
| 7 | `drift-pattern-analyzer` | C4 | rapports S2 | Extrait ≥ 1 pattern connu |
| 8 | `prevention-rule-generator` | C4 | registre dérives | `prevention-rules.json` peuplé |
| 9 | `prevention-rule-tester` (sandbox) | C5 | prévention-rules.json | Règle testée avant activation ; 0 faux positif |
| 10 | `auto-doc-generator` | C5 | `strata-enum.json` | Régénère schéma P2 / citoyens / règles quand l'enum évolue |
| 11 | `rule-version-manager` | C5 | prévention-rules.json | Versioning + rollback des règles |
| 12 | `drift-analyzer-citizen` | C4 | S7, S8, S9 | Déclaré dans vex.yaml |
| 13 | `governance-health-citizen` | C7 | tous citoyens | `governance-health.json` généré, alerte ISSUES si dérive répétée |
| 14 | Intégration `vex.yaml` (C2, C4, C7 déclarés) | C1/C4/C7 | C2, C4, C7 | Citizens présents dans vex.yaml sans intervention manuelle |

---

## 5. Critères de validation enrichis (exit 0 requis)

Après implémentation complète :

1. `pre-mutation-identity-gate gate <fichier_conforme>` → exit 0
2. `pre-mutation-identity-gate gate <fichier_non_conforme>` → exit 1 (blocage pré-mutation)
3. Commit d'un `REPO.yaml` avec `stratum: L999` rejeté par pre-commit (exit 1)
4. Modification d'un `REPO.yaml` → `identity-sync-citizen` détecte en < 10 s → `index-drift-detector --repair` exit 0
5. `strate-guard --strict` → exit 0 (aucun écart non documenté)
6. `index-drift-detector` → exit 0 (0 dérive sur le périmètre géré)
7. `stratum-enum-validator --all-index` → exit 0 (0 rejet sur toutes les entrées)
8. `drift-pattern-analyzer` → extrait ≥ 1 pattern des dérives connues
9. `prevention-rule-generator` → `prevention-rules.json` non vide, valide JSON, versionné
10. `prevention-rule-tester` → règle candidate testée sur échantillon ; 0 faux positif avant activation
11. `auto-doc-generator` → modification de `strata-enum.json` entraîne régénération partielle du schéma/citoyens
12. `rule-version-manager` → rollback d'une règle régressée possible (exit 0)
13. `coherence-tripartite.json` → hash signé vérifiable ; ancre concordante dans `vex.yaml` et `stratum-index.json`
14. `governance-health.json` → JSON valide, `sante_globale` = "verte", métriques présentes
15. `vex.yaml` déclare `identity-sync-citizen` (renforcé), `drift-analyzer-citizen`, `governance-health-citizen` (auto-enregistrement)
16. Alerte `ISSUES/` levée si une dérive se répète > N fois

---

## 6. Risques et atténuation enrichis

| Risque | Atténuation |
|--------|-------------|
| Pre-commit trop strict bloque des modifications légitimes | `.githooks` permet `--no-verify` avec dérogation documentée dans `corrections-appliquees.yaml` |
| Règle de prévention générée crée des faux positifs | Auto-test obligatoire (C5) avant activation ; rollback via `rule-version-manager` |
| Boucle infinie C2 → C3 → modification → C2 | Déduplication par hash de fichier : relancer seulement si le hash change |
| Citizen C2/C4/C7 oublié dans `vex.yaml` | Auto-enregistrement : chaque citizen s'inscrit lui-même dans `vex.yaml` au premier lancement |
| Schéma P2 divergent entre `REPO-STANDARDS` et `sot/` | `auto-doc-generator` unifie : une seule source de vérité, l'autre est générée |
| `index-drift-detector --repair` supprime par erreur | `--dry-run` par défaut, `--repair` explicite requis ; sauvegarde `.bak` avant modification |
| Règle régressée après activation | `rule-version-manager` permet rollback vers version précédente |
| Modification manuelle non autorisée du disque/index/vex | Hash signé C6 détecte l'écart et lève une alerte via C7 |

---

## 7. Preuves matérielles attendues

- `coherence-tripartite.json` créé et valide (JSON parsable, hash signé, ancre de vérité)
- `drift-patterns-registry.yaml` créé
- `prevention-rules.json` créé (vide initial, puis peuplé et versionné par C4/C5)
- `governance-health.json` créé (JSON valide, métriques de santé)
- `pre-mutation-identity-gate` avec SKILL.md + CLI `gate`
- `prevention-rule-tester` avec SKILL.md (sandbox)
- `auto-doc-generator` avec SKILL.md
- `rule-version-manager` avec SKILL.md (versioning + rollback)
- `identity-sync-citizen` renforcé (watch push-based, auto-enregistrement)
- `drift-analyzer-citizen` déclaré dans `vex.yaml`
- `governance-health-citizen` déclaré dans `vex.yaml`
- `.githooks/pre-commit` et `pre-push` invoquent le gate
- `strate-guard --strict` exit 0, `index-drift-detector` exit 0, `stratum-enum-validator --all-index` exit 0

---

## 8. Nature de la solution (vision méta-poïétique)

Ce n'est **pas seulement des skills**. C'est une **architecture de gouvernance métapoïétique** : le système conçoit ses propres règles de prévention, les teste dans une sandbox, les active, s'auto-documente, s'auto-enregistre dans VEX, et s'auto-santé via `governance-health.json`.

| Rôle | Élément | Nature |
|------|---------|--------|
| **Gardien pré-mutation** | `pre-mutation-identity-gate` | Manager / Engine (C1) |
| **Détecteur résident** | `identity-sync-citizen` (renforcé) | Citizen VEX push-based (C2) |
| **Réparateur** | `index-drift-detector --repair` | Skill d'exécution (C3) |
| **Analyste des dérives** | `drift-pattern-analyzer` | Skill / Agent de pensée (C4) |
| **Générateur de règles** | `prevention-rule-generator` | Skill / Métamoteur (C4) |
| **Testeur de règles (sandbox)** | `prevention-rule-tester` | Skill métapoïétique (C5) |
| **Générateur de doc auto** | `auto-doc-generator` | Skill métapoïétique (C5) |
| **Gestionnaire de versions** | `rule-version-manager` | Skill métapoïétique (C5) |
| **Analyste résident** | `drift-analyzer-citizen` | Citizen VEX périodique (C4) |
| **Citoyen de santé** | `governance-health-citizen` | Citizen VEX périodique (C7) |
| **Source de vérité cohérence** | `coherence-tripartite.json` | Primitive M3 (C0/C6) |
| **Registre des dérives** | `drift-patterns-registry.yaml` | Primitive M3 (C0) |
| **Règles de prévention versionnées** | `prevention-rules.json` | Primitive M3 (C0/C5) |
| **Tableau de bord de santé** | `governance-health.json` | Primitive M3 (C7) |

**Le système ne se contente plus de corriger : il apprend de ses propres dérives, teste ses propres règles, documente sa propre évolution, et s'enregistre seul dans VEX.** C'est de la véritable métapoïèse.

---

## 9. Recommandation de déploiement

Si les critères de validation du plan actuel (T1→T8) sont déjà atteints, ce plan enrichi est la **roadmap de passage à l'échelle métapoïétique**. L'implémentation peut se faire de façon incrémentale, phase par phase, sans casser l'existant.

Fin du plan. Cet objet est prêt pour implémentation par un agent Act. Le plan est sauvegardé à :

`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797142279623-gouvernance-autopoietique-prevention.md`
