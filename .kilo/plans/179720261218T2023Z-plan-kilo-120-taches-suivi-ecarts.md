# Plan Kilo — 120 tâches (suite du plan 90)
Généré : 20261218T2150Z
Politique d'autonomie : autorisation complète d'implémenter sans GO ni confirmation jusqu'au rapport final unique.
Gates uniquement irréversibles (destruction, suppression, push, merge, schéma, coût, publication, résident, exposition) : préparés, documentés, non exécutés. Ligne unique au rapport final pour chaque gate.
Anti-collision : plans citizen, diffscope, vague 1 registres — git pull effectué sur SKILLS (up to date) avant toute écriture registre.
Suite directe des écarts prouvés du plan 90 tâches (CITIZENS 200/96 orphelins, DAX 1 roadmap disque/8 DB, SKILLS 849 disque/665 registre, SOT 189, clone 772/35 uniques, pont 8796/WAZAA absents).

================================================================================
PHASE A — CITIZENS (200 citoyens, 96 orphelins, cible 261) : tâches 1-15
================================================================================

T-01 — Vérifier les 96 orphelins CITIZENS par deux routes (Test-Path + glob citizens/)
  Objectif : Confirmer chaque orphelin introuvable après deux routes indépendantes.
  Preuve : t-01-orphelins-deux-routes-*.json (id, chemin, route1, route2, statut final)

T-02 — Corriger les pointeurs cassés des 96 orphelins (réversible, sauvegarde hashée)
  Objectif : Mettre à jour les chemins dans CITIZENS.yaml quand le citoyen existe sous un autre nom.
  Preuve : t-02-correction-pointeurs-*.json (id, ancien chemin, nouveau chemin, réversible)

T-03 — Marquer les orphelins véritablement introuvables (statut introuvable explicite)
  Objectif : Aucun orphelin sans statut explicite.
  Preuve : t-03-orphelins-statut-explicite-*.json

T-04 — Recalculer le total CITIZENS après corrections (cible 261)
  Objectif : total, actifs, planned cohérents avec le fichier sur disque.
  Preuve : t-04-recalcul-total-citoyens-*.json

T-05 — Vérifier VEX contre CITIZENS 261 (doublon, absent, divergent)
  Objectif : Aucun pointeur VEX cassé, aucune fusion silencieuse.
  Preuve : t-05-ecarts-vex-contre-citoyens-*.json

T-06 — Écrire le pointeur secondaire VEX vers CITIZENS (si absent)
  Objectif : VEX pointe vers CITIZENS comme registre qui fait foi.
  Preuve : t-06-pointeur-vex-citoyens-*.json

T-07 — Tracer les compteurs CITIZENS historiques (47/98/108/188/195/261)
  Objectif : Chaque compteur lié à une source datée, faux corrigés.
  Preuve : t-07-compteurs-citoyens-historiques-*.json

T-08 — Commit local CITIZENS si versionné (un commit par sujet)
  Objectif : Commit des corrections de pointeurs et compteurs.
  Preuve : t-08-commit-citoyens-*.json (HEAD avant/après, message)

T-09 — Vérifier qu'aucune suppression n'a eu lieu sur CITIZENS
  Objectif : HEAD n'a pas avancé par merge/push, aucun fichier supprimé.
  Preuve : t-09-verification-aucune-destruction-citoyens-*.json

T-10 — Documenter les 61 orphelins vs 96 réels (écart nommé)
  Objectif : L'écart 61→96 est expliqué par le récalc T-03.
  Preuve : t-10-ecart-orphelins-61-vs-96-*.json

T-11 — Valider le schéma CITIZENS.yaml (colonnes requises : id, path, statut, stratum)
  Objectif : Chaque entrée a les colonnes requises.
  Preuve : t-11-schema-citoyens-*.json

T-12 — Vérifier les entry_points des citoyens (run.py, vex.yaml, SKILL.md existent)
  Objectif : Chaque citoyen déclaré a un point d'entrée résoluble.
  Preuve : t-12-entry-points-citoyens-*.json

T-13 — Classer les citoyens par strate (L3_EMERGENCE, etc.)
  Objectif : Répartition par strate cohérente avec le schéma.
  Preuve : t-13-repartition-citoyens-strate-*.json

T-14 — Commit local final CITIZENS (si des changements restent)
  Objectif : Un commit atomique par sujet.
  Preuve : t-14-commit-final-citoyens-*.json

T-15 — Rapport phase A : CITIZENS cohérent, orphelins classés
  Objectif : Synthèse de la phase A avec preuves.
  Preuve : t-15-rapport-phase-A-citoyens-*.json

================================================================================
PHASE B — DAX (roadmaps RM-01..RM-07 + GeriCode, proofs, git_proofs) : tâches 16-30
================================================================================

T-16 — Inventorier les 8 roadmaps DAX par source primaire (fichier + DB)
  Objectif : RM-01 à RM-07 + GeriCode, IDs uniques, aucun lien pendant.
  Preuve : t-16-inventaire-roadmaps-dax-*.json

T-17 — Créer les fichiers roadmaps RM-04 à RM-07 manquants sur disque
  Objectif : Fichier RM-04.md à RM-07.md dans DAX/ROADMAPS/ (statut proposed).
  Preuve : t-17-creation-roadmaps-RM-04-a-07-*.json

T-18 — Créer le fichier roadmap GeriCode manquant sur disque
  Objectif : Fichier GeriCode.md dans DAX/ROADMAPS/ (statut proposed).
  Preuve : t-18-creation-roadmap-gericode-*.json

T-19 — Vérifier l'unicité des IDs de roadmaps (RM-01..RM-07, GeriCode)
  Objectif : Aucun doublon d'ID.
  Preuve : t-19-unicite-ids-roadmaps-*.json

T-20 — Recompter proofs sur la copie de travail DAX (lecture seule)
  Objectif : 3675 proofs, comparaison avec l'existant.
  Preuve : t-20-recompte-proofs-dax-*.json

T-21 — Recompter git_proofs sur la copie de travail DAX
  Objectif : 2308 git_proofs, quantification REPLACE_TS.
  Preuve : t-21-recompte-git-proofs-dax-*.json

T-22 — Quantifier REPLACE_TS dans git_proofs (lignes, origine, correctif)
  Objectif : Nombre de lignes REPLACE_TS, correctif préparé sur copie.
  Preuve : t-22-quantifier-replace-ts-*.json

T-23 — Quantifier les proofs à hash vide (10)
  Objectif : Liste des 10 proofs, cause, recalcul possible ou non.
  Preuve : t-23-proofs-hash-vide-*.json

T-24 — Préparer le remplissage de dax_entities_unified (pilotes à 0 entité)
  Objectif : GOVERNANCE-HUB, DAX, TOPOS, NEXUS, REPO-STANDARDS, unified-design.
  Preuve : t-24-preparer-remplissage-dax-entities-*.json

T-25 — Tester la migration DAX sur copie (intégrité, clés, rollback)
  Objectif : PRAGMA integrity_check OK, rollback par restauration sauvegarde hashée.
  Preuve : t-25-test-migration-dax-copie-*.json

T-26 — Chercher preuves placeholder et dates littérales dans toute la DB DAX
  Objectif : Liste exhaustive hashée (TODO, PLACEHOLDER, 0001-01-01, 1970-01-01).
  Preuve : t-26-placeholder-dates-dax-*.json

T-27 — Documenter le schéma réel de DAX (tables, colonnes, types)
  Objectif : Écart vs documentation existante, correction réversible.
  Preuve : t-27-schema-reel-dax-*.json

T-28 — Gate schéma DAX préparé en une ligne (migration sur copie, DB réelle non exécutée)
  Objectif : Ligne unique GATE-DAX-SCHEMA.
  Preuve : t-28-gate-schema-dax-*.json

T-29 — Commit local DAX si versionné (documentation schéma, pas de push)
  Objectif : Un commit par sujet, aucun push.
  Preuve : t-29-commit-dax-*.json

T-30 — Rapport phase B : DAX roadmaps, proofs, entités cohérents
  Objectif : Synthèse de la phase B.
  Preuve : t-30-rapport-phase-B-dax-*.json

================================================================================
PHASE C — SKILLS (849 disque vs 665 registre, doublons, 10 chemins manquants) : tâches 31-45
================================================================================

T-31 — Recompter SKILL.md sur disque (méthode A git ls-files, méthode B Get-ChildItem)
  Objectif : Expliquer l'écart avec 665 (registre) et 174 (MANIFEST).
  Preuve : t-31-recompte-skill-md-*.json

T-32 — Valider REGISTRY SKILLS (schéma, IDs uniques, chemins existants)
  Objectif : Test négatif sur entrée cassée en copie.
  Preuve : t-32-validation-registry-skills-*.json

T-33 — Résoudre les 10 chemins manquants dans REGISTRY SKILLS
  Objectif : Chemin corrigé ou entrée marquée introuvable.
  Preuve : t-33-correction-chemins-registre-*.json

T-34 — Résoudre le doublon EPIC-SKILLS-AGENTIC-004 (déjà fait en T-12 plan 90, vérifier)
  Objectif : Confirmation que l'ancien ID ne résout plus, nouveau ID -bis résout.
  Preuve : t-34-verification-doublon-004-*.json

T-35 — Valider MANIFEST SKILLS (skillsCount 174, cohérence avec REGISTRY)
  Objectif : Écart 174 vs 665 expliqué.
  Preuve : t-35-validation-manifest-skills-*.json

T-36 — Vérifier qu'aucun doublon de SKILL.md n'existe sur disque
  Objectif : Test négatif, pas de fichier dupliqué.
  Preuve : t-36-aucun-doublon-skill-md-*.json

T-37 — Commit local SKILLS si versionné (corrections registre, pas de push)
  Objectif : Un commit par sujet.
  Preuve : t-37-commit-skills-*.json

T-38 — Vérifier qu'aucune suppression n'a eu lieu sur SKILLS
  Objectif : HEAD n'a pas avancé par merge/push.
  Preuve : t-38-verification-aucune-destruction-skills-*.json

T-39 — Rapport phase C : SKILLS registre/disque/MANIFEST cohérents
  Objectif : Synthèse de la phase C.
  Preuve : t-39-rapport-phase-C-skills-*.json

T-40 — (réserve phase C) Vérification croisée registre vs disque vs MANIFEST
  Objectif : Tous les écarts nommés.
  Preuve : t-40-croisement-registre-disque-manifest-*.json

T-41 — (réserve phase C) Documentation des écarts résiduels SKILLS
  Objectif : Aucun écart sans nom.
  Preuve : t-41-ecarts-residuels-skills-*.json

T-42 — (réserve phase C) Préparation gate suppression SKILLS (si nécessaire)
  Objectif : Ligne unique GATE-SUPPRESSION-SKILLS, non exécuté.
  Preuve : t-42-gate-suppression-skills-*.json

T-43 — (réserve phase C) Préparation gate merge SKILLS (si nécessaire)
  Objectif : Ligne unique GATE-MERGE-SKILLS, non exécuté.
  Preuve : t-43-gate-merge-skills-*.json

T-44 — (réserve phase C) Préparation gate push SKILLS
  Objectif : Ligne unique GATE-PUSH-SKILLS, sauvegarde hashée, rollback.
  Preuve : t-44-gate-push-skills-*.json

T-45 — (réserve phase C) Synthèse phase C
  Objectif : Toutes les tâches de la phase C documentées.
  Preuve : t-45-synthese-phase-C-*.json

================================================================================
PHASE D — SOT (189 entrées, depends_on, bridges, absents DAX) : tâches 46-60
================================================================================

T-46 — Recompter les 189 entrées SOT par strate
  Objectif : Total 189, par strate, actifs, dormants.
  Preuve : t-46-recompte-sot-189-*.json

T-47 — Tracer les compteurs SOT annoncés (152/189/209/220+) à leur source
  Objectif : Chaque compteur lié à une source datée.
  Preuve : t-47-tracage-compteurs-sot-*.json

T-48 — Liste des 50 entrées SOT absentes de DAX (recalcul par nom exact)
  Objectif : Deux routes de recherche, introuvable distingué d'inexistant.
  Preuve : t-48-sot-absents-dax-50-*.json

T-49 — Remplir depends_on et bridges du SOT depuis références explicites prouvées
  Objectif : Champ vide quand la preuve manque, jamais deviné.
  Preuve : t-49-depends-on-bridges-sot-*.json

T-50 — Reclasser les entrées dont le rôle est outil_ecosysteme (prouvé par repo)
  Objectif : Reste nommé comme écart, jamais deviné.
  Preuve : t-50-reclassement-role-outil-ecosysteme-*.json

T-51 — Vérifier qu'aucune entrée SOT n'a de local_path hors strate L*
  Objectif : Conformité clone-causal-prevention.
  Preuve : t-51-verification-local-path-strate-*.json

T-52 — Commit local SOT si versionné (corrections depends_on, bridges, rôles)
  Objectif : Un commit par sujet, aucun push.
  Preuve : t-52-commit-sot-*.json

T-53 — Vérifier qu'aucune suppression n'a eu lieu sur SOT
  Objectif : HEAD n'a pas avancé par merge/push.
  Preuve : t-53-verification-aucune-destruction-sot-*.json

T-54 — Rapport phase D : SOT cohérent, 189 entrées, dépendances prouvées
  Objectif : Synthèse de la phase D.
  Preuve : t-54-rapport-phase-D-sot-*.json

T-55 — (réserve phase D) Vérification croisée SOT vs DAX vs 9 racines
  Objectif : Écarts nommés.
  Preuve : t-55-croisement-sot-dax-racines-*.json

T-56 — (réserve phase D) Documentation des écarts résiduels SOT
  Objectif : Aucun écart sans nom.
  Preuve : t-56-ecarts-residuels-sot-*.json

T-57 — (réserve phase D) Préparation gate suppression SOT (si nécessaire)
  Objectif : Ligne unique, non exécuté.
  Preuve : t-57-gate-suppression-sot-*.json

T-58 — (réserve phase D) Préparation gate merge SOT (si nécessaire)
  Objectif : Ligne unique, non exécuté.
  Preuve : t-58-gate-merge-sot-*.json

T-59 — (réserve phase D) Préparation gate push SOT
  Objectif : Ligne unique, sauvegarde, rollback.
  Preuve : t-59-gate-push-sot-*.json

T-60 — (réserve phase D) Synthèse phase D
  Objectif : Toutes les tâches de la phase D documentées.
  Preuve : t-60-synthese-phase-D-*.json

================================================================================
PHASE E — Clone SKILLS hors strate (772, 35 uniques, définition illégitime) : tâches 61-70
================================================================================

T-61 — Recompte exact SKILL.md du clone hors strate (772 confirmé)
  Objectif : Méthode A + méthode B, verdict 772 vs 464.
  Preuve : t-61-recompte-clone-hors-strate-*.json

T-62 — Diff de contenu clone vs canonique (fichiers uniques, divergents, hash)
  Objectif : 35 uniques clone, 8388 uniques canon, 131 divergents.
  Preuve : t-62-diff-clone-canonique-*.json

T-63 — Vérifier que les 35 uniques du clone sont rapatriés en zone de tri (plan 90 T-43)
  Objectif : Manifeste hashé, aucune suppression.
  Preuve : t-63-verification-rapatriement-35-uniques-*.json

T-64 — Définir « clone illégitime » depuis conventions de strates (statut proposed)
  Objectif : Définition écrite, écarts nommés si manquants.
  Preuve : t-64-definition-clone-illegitime-*.json

T-65 — Classer le clone hors strate : garder / archiver en copie / candidat suppression
  Objectif : Aucune suppression exécutée.
  Preuve : t-65-classement-clone-hors-strate-*.json

T-66 — Préparer gate suppression clone hors strate (si candidat suppression)
  Objectif : Ligne unique GATE-SUPPRESSION-CLONE, sauvegarde, rollback.
  Preuve : t-66-gate-suppression-clone-*.json

T-67 — Préparer gate merge clone hors strate (si merge nécessaire)
  Objectif : Ligne unique GATE-MERGE-CLONE, non exécuté.
  Preuve : t-67-gate-merge-clone-*.json

T-68 — Rapport phase E : clone hors strate classé, 35 uniques rapatriés
  Objectif : Synthèse de la phase E.
  Preuve : t-68-rapport-phase-E-clone-*.json

T-69 — (réserve phase E) Vérification qu'aucun fichier du clone n'a été supprimé
  Objectif : Mention explicite.
  Preuve : t-69-aucune-suppression-clone-*.json

T-70 — (réserve phase E) Synthèse phase E
  Objectif : Toutes les tâches de la phase E documentées.
  Preuve : t-70-synthese-phase-E-*.json

================================================================================
PHASE F — Registres maîtres (cohérence, compteurs) : tâches 71-80
================================================================================

T-71 — Rapport de cohérence des registres (un compteur par registre, une source, une date)
  Objectif : SKILLS REGISTRY, SKILLS MANIFEST, CITIZENS.yaml, VEX, SOT, TOPOS, NEXUS, REPO-STANDARDS, DAX.
  Preuve : t-71-rapport-coherence-registres-*.json

T-72 — Vérifier TOPOS topology.yaml (réparation en copie si invalide)
  Objectif : Validation YAML, diff minimal, commit local si tests verts.
  Preuve : t-72-verification-topos-topology-*.json

T-73 — Vérifier TOPOS pointeurs vers ADR-2026-12-17-003 et fiches environnements
  Objectif : Présence textuelle, cible déclarée, résolu.
  Preuve : t-73-verification-topos-pointeurs-*.json

T-74 — Inventorier NEXUS coquilles *_ir vides (contenu réel vs déclaré)
  Objectif : Couche minimale proposée (statut proposed, pas de sémantique inventée).
  Preuve : t-74-inventaire-coquilles-nexus-*.json

T-75 — Isoler REPO-STANDARDS cœur RSS réel des dossiers
  Objectif : Carte consommateurs (par copie vs par pointeur), écarts nommés.
  Preuve : t-75-isoler-coeur-rss-*.json

T-76 — Vérifier unified-design paradigme 9 (statut proposed confirmé ou réfuté)
  Objectif : Aucun passage en figé sans arbitrage Geri.
  Preuve : t-76-verification-paradigme-9-*.json

T-77 — Vérifier ONTOLOGY et pôle neurosémantique (4 commits, statut proposed)
  Objectif : Pointeurs CTULU vérifiés, gate DevTools rglob retesté.
  Preuve : t-77-verification-ontology-pole-*.json

T-78 — Commit local registres si versionné (corrections, pas de push)
  Objectif : Un commit par sujet.
  Preuve : t-78-commit-registres-*.json

T-79 — Vérifier qu'aucune suppression n'a eu lieu sur les registres
  Objectif : HEAD n'a pas avancé par merge/push.
  Preuve : t-79-verification-aucune-destruction-registres-*.json

T-80 — Rapport phase F : registres maîtres cohérents
  Objectif : Synthèse de la phase F.
  Preuve : t-80-rapport-phase-F-registres-*.json

================================================================================
PHASE G — Pont Muse ↔ Kilo T0 (serveur 8796, WAZAA, exposition) : tâches 81-90
================================================================================

T-81 — Reproduire localement la fenêtre T0 (serveur, health, list_roots, read_file, git_status)
  Objectif : Exit codes et logs, cause prouvée non supposée.
  Preuve : t-81-reproduction-fenetre-t0-*.json

T-82 — Diagnostiquer la cause des trois échecs d'appel Muse
  Objectif : Processus, port 8796, PID périmé, server config.
  Preuve : t-82-diagnostic-echecs-muse-*.json

T-83 — Corriger la cause de façon réversible (sauvegarde hashée config et server.py)
  Objectif : Correction appliquée, réversible.
  Preuve : t-83-correction-cause-reversible-*.json

T-84 — Retester les refus (.env, agent_keys.json, traversée hors racine, symlink, junction, taille, binaire)
  Objectif : Chaque refus avec son code.
  Preuve : t-84-retest-refus-*.json

T-85 — Vérifier .git/index inchangé sur les 9 racines (hash avant/après)
  Objectif : Index inchangé.
  Preuve : t-85-git-index-inchange-9-racines-*.json

T-86 — Vérifier ACL du fichier token (état actuel, durcissement si réversible)
  Objectif : Écart SeSecurityPrivilege nommé si bloquant.
  Preuve : t-86-acl-token-*.json

T-87 — Auditer le log du pont (entrées, absence de token, absence contenu fichier, rotation)
  Objectif : Rotation vérifiée.
  Preuve : t-87-audit-log-pont-*.json

T-88 — Écrire et tester en local la procédure d'ouverture et fermeture de fenêtre
  Objectif : Démarrage, health, fermeture, port fermé prouvé, aucun processus résident.
  Preuve : t-88-procedure-ouverture-fermeture-*.json

T-89 — Gate exposition T0 préparé en une ligne (fenêtre tailnet sur GO final de Geri)
  Objectif : Durée et fermeture incluses, aucune exposition exécutée.
  Preuve : t-89-gate-exposition-t0-*.json

T-90 — Mettre à jour le README du pont (diagnostic, correctif, procédure, commit local si versionné)
  Objectif : Commit local si versionné.
  Preuve : t-90-readme-pont-*.json

================================================================================
PHASE H — IDs, épics, tâches et preuves fines : tâches 91-100
================================================================================

T-91 — Inventaire des IDs RM, EPIC, TASK des 7 pilotes (unicité, format, collisions)
  Objectif : Liste exhaustive hashée, collisions détectées.
  Preuve : t-91-inventaire-ids-*.json

T-92 — Classer chaque épic sans tâche et chaque tâche sans épic
  Objectif : Couche manquante créée en proposed quand le format le permet.
  Preuve : t-92-classement-epic-tache-*.json

T-93 — Compteurs exacts GOVERNANCE-HUB et REPO-STANDARDS (fin des ~71 et ~75)
  Objectif : Compteur exact par type de fichier.
  Preuve : t-93-compteurs-exacts-govhub-rs-*.json

T-94 — Compteurs exacts WAZAA bonus (fichiers, citizens, topics, zones sensibles refusées)
  Objectif : Citizens et topics recomptés.
  Preuve : t-94-compteurs-wazaa-*.json

T-95 — Attacher les preuves aux épics (commit/hash vérifiable, sinon attested ou described)
  Objectif : Jamais proven sans artefact.
  Preuve : t-95-preuves-epics-*.json

T-96 — Chaîne de supersession des rapports (chaque chiffre supersédé relié à son remplaçant)
  Objectif : Aucun ancien chiffre sans remplaçant.
  Preuve : t-96-chaine-supersession-*.json

T-97 — Relire le cache causal phases A à C (REF-089/090 selon définition figée)
  Objectif : Golden recalculé, correction préparée et testée en copie.
  Preuve : t-97-relire-cache-causal-*.json

T-98 — Recompter relations du cache et citants de REF-042 (écarts 58→62, 18→19)
  Objectif : Écart expliqué ou nommé défaut.
  Preuve : t-98-recompter-relations-cache-*.json

T-99 — Valider .causal (bijectivité et acyclicité) sur corpus disponible
  Objectif : paramètre: et outil: selon définition figée 2026-12-16.
  Preuve : t-99-valider-causal-*.json

T-100 — Relire écart KG-CAUSAL disque vs ENV0 (commit de2da0f, bloc Suite C)
  Objectif : Gate push préparé en une ligne.
  Preuve : t-100-relire-ecart-kg-causal-*.json

================================================================================
PHASE I — Vérification croisée et autopoïèse : tâches 101-110
================================================================================

T-101 — Relecture indépendante du travail du plan 120 (chaque affirmation reliée à son artefact)
  Objectif : Seconde passe outillée.
  Preuve : t-101-relecture-independante-*.json

T-102 — Audit des incohérences rapport vs diff vs tests vs état Git
  Objectif : Toute incohérence corrigée ou nommée.
  Preuve : t-102-audit-incoherences-*.json

T-103 — Commits locaux atomiques par repo et sujet (messages nommant chiffres et preuves)
  Objectif : Liste des commits avec HEAD avant/après.
  Preuve : t-103-commits-locaux-*.json

T-104 — Vérification finale des 9 racines (HEAD, status, aucun changement perdu)
  Objectif : Sauvegarde hashée de tout fichier touché retrouvable.
  Preuve : t-104-verification-finale-9-racines-*.json

T-105 — Snapshot final régénéré après écritures (2 passes identiques)
  Objectif : Diff vs snapshot T-7 expliqué ligne à ligne.
  Preuve : t-105-snapshot-final-regene-*.json

T-106 — Paquet constellation final régénéré sur le snapshot final
  Objectif : Contrôles inter-lentilles verts ou écarts nommés.
  Preuve : t-106-paquet-constellation-final-*.json

T-107 — Liste des gates préparés (une ligne chacun : push, suppressions, merges, schéma DAX, exposition T0)
  Objectif : Chacun avec sauvegarde et rollback.
  Preuve : t-107-liste-gates-prepares-*.json

T-108 — Décisions prises seul pendant le plan (contexte, convention, alternative, coût retour)
  Objectif : Liste complète.
  Preuve : t-108-decisions-prises-seules-*.json

T-109 — Rapport final unique (preuves, hash, commits, écarts, décisions, gates, plan suivant)
  Objectif : Mention silence jusqu'à arbitrage de Geri.
  Preuve : t-109-rapport-final-*.json

T-110 — (réserve phase I) Vérification qu'aucune suppression/merge/push dans les phases A à I
  Objectif : Status et log à l'appui, suppression=0, merge=0, push=0.
  Preuve : t-110-verification-aucune-destruction-*.json

================================================================================
PHASE J — Plan suivant plus long (150 tâches) : tâches 111-120
================================================================================

T-111 — Générer le plan suivant (150 tâches) depuis les écarts prouvés du plan 120
  Objectif : Même politique d'autonomie, aucun GO intermédiaire prévu.
  Preuve : fichier plan 150 tâches sous .kibo/plans/

T-112 — Vérifier que le plan 150 traite tous les écarts résiduels du plan 120
  Objectif : Aucun écart sans tâche correspondante.
  Preuve : t-112-verification-couverture-ecarts-*.json

T-113 — Documenter la politique d'autonomie en tête du plan 150
  Objectif : Autorisation complète, gates irréversibles préparés uniquement.
  Preuve : t-113-politique-autonomie-plan-150-*.json

T-114 — Préparer les gates irréversibles du plan 150 (lignes uniques)
  Objectif : Push, suppressions, merges, schéma, exposition — préparés non exécutés.
  Preuve : t-114-gates-plan-150-*.json

T-115 — Rapport de transition plan 120 → plan 150
  Objectif : Ce qui est fait, ce qui reste, écarts nommés.
  Preuve : t-115-rapport-transition-*.json

T-116 — (réserve phase J) Commit final du plan 120 si versionné
  Objectif : Un commit par sujet, aucun push.
  Preuve : t-116-commit-final-plan-120-*.json

T-117 — (réserve phase J) Vérification qu'aucune destruction dans le plan 120
  Objectif : suppression=0, merge=0, push=0.
  Preuve : t-117-verification-aucune-destruction-plan-120-*.json

T-118 — (réserve phase J) Archivage des preuves du plan 120
  Objectif : Tous les artefacts JSON conservés dans .kibo/cache/.
  Preuve : t-118-archivage-preuves-*.json

T-119 — (réserve phase J) Préparation du rapport final plan 120
  Objectif : Preuves, hash, commits, écarts, décisions, gates, plan 150 joint.
  Preuve : t-119-preparation-rapport-final-*.json

T-120 — Rapport final unique plan 120 + mention silence jusqu'à arbitrage de Geri
  Objectif : Clôture du plan 120, plan 150 joint.
  Preuve : rapport-final-plan-120-*.md

================================================================================
Gates préparés (lignes uniques, non exécutés dans ce plan)
================================================================================

G1  GATE-PUSH-<repo> : sauvegarde hashée avant, rollback démontré, push non exécuté dans ce plan.
G2  GATE-SUPPRESSION-<cible> : sauvegarde hashée avant, rollback par restauration, suppression non exécutée dans ce plan.
G3  GATE-MERGE-<branche> : sauvegarde hashée avant, rollback démontré, merge non exécuté dans ce plan.
G4  GATE-SCHEMA-DAX : migration testée sur copie (intégrité OK, clés OK, rollback par restauration sauvegarde hashée), application à la DB réelle NON exécutée dans ce plan.
G5  GATE-EXPOSITION-T0 : fenêtre tailnet prête à ouvrir sur GO final de Geri, durée et fermeture incluses ; aucune exposition exécutée dans ce plan.
G6  GATE-KG-CAUSAL-PUSH : commit de2da0f préservé, bloc Suite C intact, push non exécuté dans ce plan.

================================================================================
Écarts prouvés du plan 90 à traiter dans ce plan 120
================================================================================

E1  CITIZENS 200 citoyens et 96 orphelins (cible 261 / 61 non atteint)
E2  DAX 1 roadmap disque vs 8 annoncées (RM-01..RM-07 + GeriCode en DB seulement)
E3  SKILLS 849 disque vs 665 registre / 174 MANIFEST
E4  SOT 189 entrées confirmées (compteurs 152/189/209/220+ à tracer)
E5  Clone SKILLS hors strate 772 confirmé, 35 uniques rapatriés en zone de tri
E6  Serveur pont 8796 et WAZAA introuvables à l'emplacement cherché (pas inexistants)
E7  Doublon EPIC-SKILLS-AGENTIC-004 (résolu en plan 90, à vérifier)
E8  RM-04 à RM-07 déduits non confirmés (partiel DB seulement)
E9  10 chemins manquants dans REGISTRY SKILLS
E10 TOPOS topology.yaml invalide, NEXUS coquilles *_ir, REPO-STANDARDS cœur RSS, unified-design paradigme 9

================================================================================
Fin du plan 120 — prêt pour exécution autonome
================================================================================
