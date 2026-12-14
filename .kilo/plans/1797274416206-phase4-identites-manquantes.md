# Plan — Phase 4 : Génération des identités manquantes (49 repos)

**Objectif** : Produire les fichiers d'identité (`.repo-identity.yaml` ou `REPO.yaml`) manquants à la racine des 49 clones détectés en Phase 1, afin de rendre le registre SOT ↔ disque cohérent.

**Scope** : 49 clones sans identité, répartis sur L0-CANON, L1-INFRA, L2-PLATFORM, L3-CITIZENS, L4-TOOLS, L5-ARCHIVE, L6-WORK, C:\DevTools.

**Source de vérité** : rapport Phase 1 (`D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\RAPPORT-ECARTS-SOT-DISQUE-REMOTE.md`, §6) + `identites-manquantes.json`.

---

## Contexte & état des lieux

- Phase 1 (audit lecture seule) : 240 clones inventoriés, 189 entrées SOT, 49 identités manquantes.
- Phase 2 (registre unifié) : 8 repos structurels audités, tous OK sauf REPO-STANDARDS.
- Phase 3 (correction) : remote `forgejo` (localhost) supprimé de REPO-STANDARDS. Aligné sur SOT.
- Résiduel non traité : 5 doublons SOT (DevTools ×5), 101 écarts de remote, 1 repo dormant (ENV3 sans chemin), 1 écart structurel (REPO-STANDARDS strate).
- Focus utilisateur : les 49 identités manquantes.

---

## Décisions architecturales

1. **Format d'identité** : `.repo-identity.yaml` (préféré, cohérent avec la vérification Phase 1) à la racine de chaque clone. `REPO.yaml` accepté comme alternative si déjà présent ailleurs dans l'écosystème.
2. **Schéma** : à découvrir en lisant un exemple existant (étape T0). Les champs attendus : `repo`, `name`, `remote`, `strate`, `status`, `owner`, `profil`, `role`, `local_path`, `rss_version`, `layer`, `semantic_clusters`, `pole_id`, `inherits`, `depends_on`, `bridges`, `immutable_paths`, `forbidden`, `created`, `updated`, `description`, `do_not_create`, `entity_type`.
3. **Remote** : reprendre le `remote` actuel du clone (déjà découvert en Phase 1) ; si absent, laisser un champ vide à remplir manuellement.
4. **Strate** : déduite du chemin disque (L0-CANON, L1-INFRA, etc.) ou de la SOT si le repo y est déclaré.
5. **Lecture seule / écriture ciblée** : création de fichier uniquement, aucune modification de fichier existant.
6. **HITL** : pour les 49 identités, génération automatique possible (données connues) ; validation humaine requise avant commit (pas de force-push).

---

## Risques

- Générer une identité avec un `remote` erroné (ex: remote forgejo/localhost non corrigé).
- Créer un doublon si `REPO.yaml` existe déjà côté opposé (vérifier les deux noms).
- Ne pas respecter le schéma attendu par les outils consommateurs (DAX, TOPOS, N243).
- Oublier un repo parmi les 49.

---

## Plan d'implémentation (tâches ordonnées)

### T0 — Découverte du schéma d'identité (prérequis)
Lire un exemple de `.repo-identity.yaml` existant dans un repo sain (ex: GOVERNANCE-HUB, TOPOS, DAX) pour extraire les champs obligatoires et le format exact. Définir un modèle template réutilisable.
- Livrable : `modele-identite.yaml` + liste des champs obligatoires vs optionnels.

### T1 — Inventaire précis des 49 identités manquantes
Re-générer la liste des 49 chemins sans identité à partir des données Phase 1 (`identites-manquantes.json`), en confirmant pour chacun :
- chemin disque absolu
- nom du repo
- strate
- remote actuel (si découvert)
- présence éventuelle d'un `REPO.yaml` côté opposé (éviter doublon)
- Livrable : `inventaire-49-identites.json` (chemin, remote, strate, statut).

### T2 — Génération des 49 fichiers d'identité
Script `generer-identites.py` qui, pour chacun des 49 repos :
- Vérifie l'absence de `.repo-identity.yaml` ET de `REPO.yaml`.
- Crée `.repo-identity.yaml` avec le schéma découvert (T0), rempli des données connues (remote, strate, nom, chemin).
- Laisse `description`, `owner`, `pole_id`, `role` à valeurs par défaut ou vides à compléter.
- N'écrase jamais un fichier existant.
- Livrable : 49 fichiers `.repo-identity.yaml` créés + rapport de génération.

### T3 — Validation post-génération
- Relire chaque fichier créé pour confirmer présence des champs obligatoires.
- Vérifier que `git status` montre uniquement les 49 nouveaux fichiers (aucune modification non intentionnelle).
- Relancer le script Phase 1 (lecture seule) pour confirmer que le compte d'identités manquantes passe de 49 à 0.
- Livrable : `validation-identites.md` + rapport Phase 1 mis à jour.

### T4 — Closure et reporting
- Rapport final Phase 4 : nombre d'identités créées, erreurs éventuelles, repos restant sans identité.
- Mise à jour du registre unifié Phase 2 si nécessaire.
- Recommandation pour les écarts résiduels (5 doublons SOT, 101 écarts remote, 1 repo dormant, strate REPO-STANDARDS) comme Phase 5 optionnelle.

---

## Validation attendue

- [ ] Schéma d'identité documenté (T0).
- [ ] 49 fichiers `.repo-identity.yaml` créés, un par repo manquant.
- [ ] Aucun fichier existant écrasé.
- [ ] Relance Phase 1 → identités manquantes = 0.
- [ ] Rapport de validation produit.

---

## Questions ouvertes (à résoudre avant ou pendant T0)

1. Le schéma exact des champs obligatoires n'est pas encore confirmé (à lire sur un exemple existant).
2. Pour les repos sans remote découvert (remote = None dans Phase 1), quelle valeur mettre ? (proposition : champ vide + commentaire TODO)
3. Certains des 49 repos sont des forks ou des mirrors externes (ex: `data-formulator`, `ego-lite`, `obscura`) — leur `do_not_create` et `status` doivent-ils différer ?
4. Faut-il committer les 49 fichiers en une seule branche ou par repo ?

---

## Fichiers produits attendus

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\generer-identites.py`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase4\inventaire-49-identites.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase4\validation-identites.md`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase4\RAPPORT-PHASE4-IDENTITES.md`
- 49 fichiers `.repo-identity.yaml` à la racine des clones concernés.

---

**Auteur** : Kilo (Architect)
**Date** : 2026-12-14
**Statut** : prêt pour implémentation
