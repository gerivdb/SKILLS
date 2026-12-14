# Plan — Intégration LOOPX à la gouvernance autopoïétique

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797208365860-integration-loopx-gouvernance-autopoietique.md`
**Date** : 2026-12-14
**Statut** : Prêt pour implémentation (tâches atomiques)

## Contexte

LOOPX (`D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX`) est identité-conforme (REPO.yaml avec `strate: L3-CITIZENS`, `stratum: L3-CITIZENS`, `version: 1.0.0`, `status: active`, présent dans `stratum-index.json`) et déjà déclaré comme citoyen dans `vex.yaml` (lignes 7-67, 4 daemons). Mais il est **gouvernance-découplé** :

- `REPO.yaml` manque la clé `repo` (requise par le schéma P2 → le gate le bloquerait)
- `.githooks/pre-commit` appelle ses propres scripts (PRD-MOC, MOC paths) mais pas `pre-mutation-identity-gate`
- `.githooks/pre-push` (BRGS v3.0, Guards 1-4) n'a pas de Guard 5 identité
- `identity-sync-citizen` ne surveille pas LOOPX (pas de détection push-based des dérives REPO.yaml)
- L'entrée LOOPX dans `vex.yaml` manque `stratum` et `role`

**Vision** : LOOPX intégré à la boucle métapoïétique — commits/push bloqués par le gate d'identité, dérives détectées push-based, citoyen VEX complet.

---

## Tâches atomiques (séquentielles)

### T0 — Préflight : vérifier l'environnement
- **Cible** : existence des fichiers de référence
- **Vérifier** :
  - `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\pre-mutation-identity-gate\pre_mutation_identity_gate.py` existe
  - `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\REPO.yaml` existe
  - `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\.githooks\pre-commit` existe
  - `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\.githooks\pre-push` existe
  - `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` existe
- **Critère** : tous les fichiers présents, sinon STOP

### T1 — Ajouter la clé `repo` à REPO.yaml de LOOPX (prérequis du gate)
- **Cible** : `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\REPO.yaml`
- **Modification** : ajouter `repo: gerivdb/LOOPX` (schéma P2 requiert `repo` en tant que string)
- **Critère** : `pre_mutation_identity_gate.py gate <REPO.yaml>` → exit 0 (fichier conforme)
- **Preuve** : sortie `[PRE-MUTATION] AUTORISÉ` + code de sortie 0

### T2 — Compléter l'entrée LOOPX dans vex.yaml (stratum + role)
- **Cible** : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml`
- **Modification** : dans l'entrée `name: LOOPX`, ajouter après `enabled: true` :
  - `stratum: L3-CITIZENS`
  - `role: citizen_loop_identity_guardian`
- **Critère** : YAML parseable ; l'entrée LOOPX contient `stratum` et `role`
- **Preuve** : `python -c "import yaml; yaml.safe_load(open(...))"` réussi, champ présent

### T3 — Brancher le gate dans `.githooks/pre-commit` de LOOPX (en premier)
- **Cible** : `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\.githooks\pre-commit`
- **Modification** : ajouter une check `pre-mutation-identity-gate gate REPO.yaml` en **premier** de la liste `checks`, avant `verify_prd_moc_alignment` et `audit_moc_paths`
- **Commande invoquée** : `python <SKILLS>\native\gericode\pre-mutation-identity-gate\pre_mutation_identity_gate.py gate <REPO_ROOT>/REPO.yaml`
- **Critère** : un commit avec `stratum: L999` dans REPO.yaml est rejeté (exit 1) ; un commit conforme passe (exit 0)
- **Preuve** : test sur fichier temporaire non conforme → exit 1 ; fichier conforme → exit 0

### T4 — Ajouter Guard 5 identité dans `.githooks/pre-push` de LOOPX
- **Cible** : `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\.githooks\pre-push`
- **Modification** : après Guard 4 (branch prefix), ajouter Guard 5 qui invoque `pre-mutation-identity-gate gate REPO.yaml` (ou `strate-guard` sur REPO.yaml)
- **Contrainte** : conserver Guards 1-4 intacts (compatibilité BRGS), ajouter Guard 5 en complément
- **Critère** : un push avec REPO.yaml non conforme (`stratum: L999` ou `repo: {dict}`) est bloqué (exit 1)
- **Preuve** : test sur fichier temporaire non conforme → exit 1

### T5 — Déclarer LOOPX dans le périmètre de `identity-sync-citizen`
- **Cible** : configuration du citizen `identity-sync-citizen` (renforcé, phase 6 du plan précédent) — ajouter `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX` à son périmètre watch-dir
- **Modification** : enregistrer LOOPX comme répertoire surveillé par le citizen (détection < 10s)
- **Critère** : modification de `REPO.yaml` dans LOOPX → détection < 10s → `index-drift-detector --repair` invoqué (exit 0)
- **Preuve** : log du citizen montrant la détection et l'appel au réparateur

---

## Dépendances entre tâches

- **T0** → aucune (préflight)
- **T1** → T0 (fichiers de référence doivent exister)
- **T2** → T0
- **T3** → T1 (le gate exige `repo` dans REPO.yaml, sinon il bloquerait même le conforme)
- **T4** → T1
- **T5** → T1 (le citizen répare via `index-drift-detector`, qui repose sur l'identité conforme)

---

## Risques et atténuation

| Risque | Atténuation |
|--------|-------------|
| Pre-commit trop strict bloque des modifications légitimes de LOOPX | Le gate autorise `--no-verify` avec dérogation documentée |
| `repo` manquant dans REPO.yaml → gate bloque le conforme | T1 ajoute `repo: gerivdb/LOOPX` avant T3/T4 |
| Boucle infinie C2 → C3 → modification → C2 | Déduplication par hash de fichier (dans le citizen) |
| Modification des hooks LOOPX casse la compatibilité BRGS | Conserver Guards 1-4 intacts, ajouter Guard 5 en complément (T4) |
| `identity-sync-citizen` ne connaît pas le watch-dir de LOOPX | T5 enregistre explicitement le chemin |

---

## Preuves matérielles attendues (fin de plan)

- `REPO.yaml` de LOOPX contient `repo: gerivdb/LOOPX`
- `vex.yaml` : entrée LOOPX avec `stratum: L3-CITIZENS` et `role: citizen_loop_identity_guardian`
- `.githooks/pre-commit` de LOOPX : invoque `pre-mutation-identity-gate` en premier
- `.githooks/pre-push` de LOOPX : Guard 5 identité ajouté après Guard 4
- `identity-sync-citizen` : LOOPX dans le périmètre surveillé
- Critères validés : gate conforme exit 0, gate non conforme (L999) exit 1, YAML vex valide

---

**Fin du plan.** Cet objet est prêt pour implémentation par un agent Act.
