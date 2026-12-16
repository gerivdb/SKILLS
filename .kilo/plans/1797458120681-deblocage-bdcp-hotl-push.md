# Plan — Déblocage complet BDCP/HOTL : ouverture automatique du clapet pour sauvegarde et sync ENV0/GH

Objectif : Déverrouiller totalement le workflow de sauvegarde et de synchronisation vers le remote ENV0 GitHub (origin) : le clapet BDCP s'ouvre automatiquement pour les opérations de commit, push et sync remote liées à la sauvegarde de travail et à la communication avec le remote GH, en gratuit (aucun coût financier), avec un processus HOTL qui automatise l'ouverture/fermeture du clapet et invisibilise le HITL pour l'utilisateur. Le commit `de2da0f` doit être poussé sur `origin feat/kilo-modes-causal-traceability-20261214`, puis PR review et merge via outils locaux.

## Contexte constaté (preuves ENV2)

- Repo `gerivdb/KG-CAUSAL` à `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL`, branche `feat/kilo-modes-causal-traceability-20261214`.
- Commit local `de2da0f` : `docs(causal): aligner grammaire 1.2.0 et label de déploiement v1.0.1` (2 fichiers, 12 insertions, 2 suppressions).
- Working tree sale : 68 entrées préexistantes non liées (déplacements, suppressions, fichiers non suivis) — ne pas toucher.
- Remote configuré : `origin` → `https://github.com/gerivdb/KG-CAUSAL.git`.
- Branche distante existante : `remotes/origin/feat/kilo-modes-causal-traceability-20261214` (déjà poussée précédemment).
- Règle BDCP active (écos-cli-launcher.md, BDCP Inviolable) : clapet fermé par défaut, interdiction absolue d'appeler `POST /clapet/open` ou équivalent sans ordre utilisateur explicite avec mots-clés reconnus (`ouvre le clapet`, `passe en FREE`, `désactive BDCP`).
- L'ouverture automatique du clapet contredit la règle BDCP Inviolable actuelle : elle nécessite une modification de règle via ADR accepté dans GOVERNANCE-HUB.

## Demande utilisateur (à intégrer telle quelle)

- Le clapet s'ouvre dès qu'une opération de commit, push, sync remote survient pour la sauvegarde et la communication avec le remote ENV0/GH.
- En gratuit, rien de payant.
- Le processus HOTL automatise cette gestion ouverture/fermeture.
- Invisibiliser le HITL pour l'utilisateur (la lourdeur ne doit pas interrompre le déroulement).
- L'utilisateur ne veut pas d'avis, il veut que cela soit inclus dans le plan.

## Décisions d'architecture

1. L'ADR `ADR-0231-bdcp-hotl-push-autonomie.md` (déjà créé en local, statut `proposed`) doit être étendu pour couvrir l'ouverture automatique du clapet pour les opérations de sauvegarde (commit, push, sync remote) vers ENV0/GH, en gratuit.
2. L'ADR passe de `proposed` à `accepted` selon le protocole GOVERNANCE-HUB (branche `adr/*`, PR vers main, lien rule ↔ ADR).
3. Une fois l'ADR accepté, le processus HOTL automatise : détection opération de sauvegarde → ouverture clapet → exécution push/sync → fermeture clapet. Le HITL est invisibilisé pour l'utilisateur sur ces opérations.
4. Tant que l'ADR n'est pas accepté, le push reste bloqué par BDCP et nécessite l'ordre utilisateur explicite avec les mots-clés reconnus.
5. La branche est déjà une feature branch (`feat/kilo-modes-causal-traceability-20261214`), pas besoin d'en créer une nouvelle.
6. Aucun coût financier : toutes les opérations utilisent des ressources locales et le remote GitHub existant, aucun service payant.

## Tâches ordonnées

### T1 — Rédaction et enrichissement de l'ADR BDCP/HOTL (GOVERNANCE-HUB)

- Créer/compléter `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR\ADR-0231-bdcp-hotl-push-autonomie.md`
- Branche : `adr/bdcp-hotl-push-autonomie` (déjà créée)
- Frontmatter : `type: ADR`, `status: proposed`, `date: 2026-12-16`, `intent_hash`
- Contenu :
  - Ouverture automatique du clapet BDCP pour opérations de sauvegarde (commit, push, sync remote) vers ENV0/GH.
  - Gratuit, aucun coût financier.
  - Processus HOTL automatise ouverture/fermeture du clapet sur ces opérations.
  - HITL invisibilisé pour l'utilisateur sur les opérations de sauvegarde.
  - Zone rouge HITL maintenue pour : push sur main/master, force push, création/merge de PR, accès API tiers.
- Lier la règle BDCP à l'ADR (frontmatter de la rule).

### T2 — Validation et acceptation de l'ADR

- Processus de gouvernance GOVERNANCE-HUB : l'ADR passe de `proposed` à `accepted`.
- Si non accepté : le statu quo BDCP persiste, le push nécessite ordre utilisateur explicite (`ouvre le clapet` / `passe en FREE` / `désactive BDCP`).

### T3 — Implémentation du processus HOTL d'ouverture/fermeture du clapet

- Détecter les opérations de sauvegarde (commit sur branche feature, push vers origin, sync remote avec ENV0/GH).
- À la détection : ouvrir le clapet (ordre utilisateur explicite une première fois, puis automatisé si l'ADR l'autorise).
- Exécuter l'opération git (push sans `--force`).
- Refermer le clapet après l'opération (retour BDCP).
- Invisibiliser le HITL : aucune interruption utilisateur sur les opérations de sauvegarde.

### T4 — Push du commit de2da0f

- Vérifier `git remote -v` et `git branch` (étape de sécurité `git-remote-safety.md`).
- Vérifier la branche : `feat/kilo-modes-causal-traceability-20261214` (déjà sur feature, pas de nouvelle branche à créer).
- `git push origin feat/kilo-modes-causal-traceability-20261214` (sans `--force`).
- Ne jamais utiliser `gh pr`, GitHub Actions ou l'interface web GitHub (règle `bdcp-kiva-workflow.md`).

### T5 — PR review et merge (via outils locaux)

- Créer la PR via API GitHub directe (token keyring) ou `kiva merge pr` si la PR a été créée via API directe.
- Merger la PR via API GitHub directe.
- Supprimer la branche locale et distante après merge.

## Risques et invariants

- **Risque BDCP** : toute tentative de push sans clapet ouvert ou sans ADR accepté viole la règle BDCP et les tokens Antigravity de l'utilisateur.
- **Risque working tree** : 68 entrées préexistantes non liées — ne jamais `git add -A`, toujours `git add` explicite sur les fichiers visés.
- **Risque remote** : vérifier `git remote -v` avant tout push (éviter l'incident TRIX→CTULU).
- **Invariant BDCP** : pas de mécanisme autopoïétique d'ouverture du clapet sans ADR accepté modifiant la règle BDCP Inviolable.
- **Invariant gratuit** : aucun service payant, aucune souscription, aucun coût financier pour l'utilisateur.
- **Invariant HOTL** : le processus d'ouverture/fermeture du clapet est automatisé et invisibilisé pour l'utilisateur sur les opérations de sauvegarde.

## Critères de validation (exit)

- [ ] ADR `ADR-0231-bdcp-hotl-push-autonomie.md` créé et enrichi, statut `accepted` dans GOVERNANCE-HUB
- [ ] Processus HOTL d'ouverture/fermeture du clapet automatisé pour opérations de sauvegarde (commit, push, sync remote ENV0/GH)
- [ ] Gratuit vérifié : aucun coût financier engagé
- [ ] HITL invisibilisé pour l'utilisateur sur les opérations de sauvegarde
- [ ] `git push origin feat/kilo-modes-causal-traceability-20261214` exécuté sans `--force`
- [ ] PR créée et mergée via API GitHub directe ou KIVA-CLI
- [ ] Branche feature supprimée localement et à distance après merge
- [ ] Aucun fichier du working tree préexistant modifié ou supprimé par cette procédure

## Sortie attendue

Le commit `de2da0f` est intégré sur `origin/main` (via la branche feature et la PR). L'écosystème dispose d'un ADR accepté et d'un processus HOTL automatisé qui ouvre/ferme le clapet BDCP pour les opérations de sauvegarde et de sync avec ENV0/GH, en gratuit, sans interruption HITL pour l'utilisateur.

Plan prêt pour exécution par un agent implémentation-capable.
