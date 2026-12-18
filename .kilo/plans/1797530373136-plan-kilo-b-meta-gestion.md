# Plan Kilo B — Méta-gestion skills / citizens / primitives PRIMUS / unified-design (27 tâches)

**Date** : 2026-12-18  
**Statut** : plan d'implémentation, non exécuté  
**G2** : jugé « ajuster » par Geri — ce plan est soumis à arbitrage Geri avant toute création  
**Périmètre** : ENV2, lecture seule sauf gate explicite, aucun nouveau registre, aucune création sans GO explicite de Geri  
**Plan file** : `.kilo\plans\1797530373136-plan-kilo-b-meta-gestion.md`

---

## Règles et contraintes (s'appliquent à toutes les phases)

### Règles absolues

1. **Lecture seule par défaut** : aucune création de fichier, aucun nouveau registre, aucune modification de dépôt sans gate explicite de Geri.
2. **Règle L20** : pas de `Get-ChildItem -Recurse` sur `D:\DO\WEB\` ; recherche ciblée uniquement si un chemin est introuvable.
3. **Règle clone-causal-prevention** : pas de clone dans `D:\DO\WEB\<NOM>` sans préfixe L*.
4. **Aucun accès au keyring, aucun jeton, aucun secret lu ou rapporté.**
5. **Aucun processus résident, aucune exposition réseau.**
6. **« Clone illégitime » reste en attente de définition Geri**, ne pas actionner.
7. **Aucune auto-validation du test d'orientation.**

### Gates

- **Gate Geri** avant toute création (skill, citizen, primitive, design, engine).
- **Gate Geri** avant toute écriture dans le DAX.
- **Gate Geri** avant toute modification de GOVERNANCE-HUB.
- **Arrêt à chaque phase** : rapport par phase, pas de continuation sans validation.
- **Interdiction totale** : aucune création sans GO explicite de Geri.

---

## Phase A — Cartographie existante (audit lecture seule, tâches A-1 à A-6)

### A-1 — SKILLS : compter et répertorier
- Compter les fichiers `SKILL.md` sur disque dans `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\`.
- Comparer avec les registres existants (chiffres 105 / 185 / autre à vérifier).
- Nommer les écarts entre disque et registre.
- **Livrable** : nombre de SKILL.md sur disque, nombre dans chaque registre, écarts nommés.

### A-2 — CITIZENS : compteurs et registre qui fait foi
- Vérifier les compteurs 47 / 188 / 98 / 195.
- Identifier les deux registres existants concernant les citoyens.
- Déclarer lequel fait foi (preuve requise).
- **Livrable** : compteurs réels par registre, registre de référence désigné.

### A-3 — PRIMUS : rôle, contenu, primitives déclarées vs présentes
- Inventorier le rôle de PRIMUS (`D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS`).
- Lister les primitives déclarées dans les registres.
- Vérifier lesquelles sont présentes sur disque.
- Relever HEAD et statut de PRIMUS.
- **Livrable** : rôle de PRIMUS, liste primitives déclarées vs présentes, écart nommé, HEAD et statut.

### A-4 — unified-design : paradigme et designs
- Inventorier les designs : meta engineering, engineering, design.
- Identifier le paradigme « 9 proposed ».
- Ne pas copier, juste inventorier.
- **Livrable** : liste des designs encontrados, paradigme identifié.

### A-5 — VEX : rôle réel et concurrence / complément
- Analyser `vex.yaml` vs CITIZENS.
- Déterminer concurrence ou complément (preuve requise).
- **Livrable** : rôle de VEX, relation vex.yaml / CITIZENS (concurrence ou complément, avec preuve).

### A-6 — Relations existantes
- **skills ↔ citizens** : liens déclarés vs liens réels vs orphelins.
- **primitives ↔ skills** : primitives PRIMUS consommées par quels skills, preuves.
- **unified-design ↔ repos** : pointeurs, copies, consommation réelle.
- **Livrable** : matrice des relations avec statut (déclaré / réel / orphelin) et preuve.

### Rapport Phase A
- Cartographie complète, écarts nommés.
- **STOP gate Geri** : pas de continuation sans validation.

---

## Phase B — Modèle de méta-gestion proposé (tâches B-1 à B-7)

### B-1 — Définir les entités
- Entités : skill, citizen, primitive, design, engine.
- Champ « un sens » par entité (pas de duplication d'information entre entités).

### B-2 — Définir les relations typées et directionnelles
- Relations typées avec direction (dépendance, consommation, extension, substitution).
- Pointeur plutôt que copie.

### B-3 — SOT par domaine proposé
- SOT skills, SOT citizens, SOT primitives, SOT designs.
- Sans nouveau registre (utiliser les existants).

### B-4 — IDs stables et corrélation inter-registres
- Format des IDs (ex: `RM-*`, `SKILL-*`, `CITIZEN-*`, `PRIMITIVE-*`, `DESIGN-*`).
- Règles de collision (homonymes, doublons).
- Corrélation skills ↔ citizens ↔ primitives ↔ designs.

### B-5 — Cycle de vie des entités
- `proposed` → `vérifié ENV2` → `publié` → `figé` → `déprécié`.

### B-6 — Gates de création
- Preuve d'absence par deux routes (pas d'auto-validation).
- Anti-prolifération (pas de doublon sans justification).
- Coût évalué avant création.

### B-7 — Critique indépendante du modèle
- Cas d'usage couverts.
- Critères de vérification du modèle.
- Critères de priorité en cas de conflit entre entités.

### Rapport Phase B
- Modèle de méta-gestion complet, critiqué, validé.
- **STOP arbitrage Geri** : pas de continuation sans validation.

---

## Phase C — Écarts et réparation bornée (tâches C-1 à C-8)

### C-1 — Skills orphelins sans citizen
- Liste chiffrée des skills sans citizen associé.

### C-2 — Citizens sans skill
- Liste chiffrée des citizens sans skill associé.

### C-3 — Primitives sans consommateur
- Liste chiffrée des primitives PRIMUS non consommées par aucun skill.

### C-4 — Doublons et homonymies
- Doublons skills / primitives, liste chiffrée.

### C-5 — Compteurs à réconcilier
- Source unique par compteur proposée (quelle est la vérité pour chaque compteur).

### C-6 — PRIMUS : primitives manquantes prouvées par usage
- Primitives manquantes identifiées par usage réel, pas inventées.

### C-7 — unified-design : designs à pointer
- Designs à pointer depuis GOVERNANCE-HUB / ONTOLOGY, pas copier.

### C-8 — Plan de réparation borné chiffré
- Chaque écriture sous gate séparée.
- Coût estimé par réparation.

### Rapport Phase C
- Écarts chiffrés, plan de réparation borné.
- **STOP gate Geri** : pas de continuation sans validation.

---

## Phase D — Pilote (tâches D-1 à D-4)

### D-1 — Pilote : 1 skill + 1 citizen + 1 primitive PRIMUS + 1 design
- Corréler des entités existantes (1 skill + 1 citizen + 1 primitive PRIMUS + 1 design), corrélation complète entre les 4. Création subordonnée à un GO séparé en Phase D.

### D-2 — Vérification Muse T0 / ENV0
- Preuves hash / HEAD sur le pilote (comparaison disque vs ENV0).

### D-3 — Test orientation méta-gestion par subagents
- Couvert vs vérifié chiffré.

### D-4 — Bilan pilote
- Ajuster / fusionner / arrêter proposé à Geri.

### Rapport Phase D
- Bilan du pilote, décision proposée à Geri.

---

## Phase E — Clôture (tâches E-1 à E-2)

### E-1 — Synthèse PROUVÉ / ATTESTÉ / DÉCRIT
- Décisions en attente listées explicitement.

### E-2 — Proposition suite 27 tâches
- Aucune création sans GO explicite.

### Rapport final (Phase E)
- Synthèse PROUVÉ / ATTESTÉ / DÉCRIT.
- **Aucune création sans GO explicite de Geri.**

---

## Tableau des 27 tâches

| Phase | Tâche | Nom | Statut | Gate requise |
|-------|-------|-----|--------|--------------|
| A | A-1 | SKILLS : compter SKILL.md et registres | en attente | Geri |
| A | A-2 | CITIZENS : compteurs et registre qui fait foi | en attente | Geri |
| A | A-3 | PRIMUS : primitives déclarées vs présentes | en attente | Geri |
| A | A-4 | unified-design : paradigme et designs | en attente | Geri |
| A | A-5 | VEX : rôle réel, vex.yaml vs CITIZENS | en attente | Geri |
| A | A-6 | Relations existantes (skills↔citizens, primitives↔skills, unified-design↔repos) | en attente | Geri |
| B | B-1 | Définir les entités (skill, citizen, primitive, design, engine) | en attente | Geri |
| B | B-2 | Définir relations typées et directionnelles | en attente | Geri |
| B | B-3 | SOT par domaine proposé | en attente | Geri |
| B | B-4 | IDs stables et corrélation inter-registres | en attente | Geri |
| B | B-5 | Cycle de vie des entités | en attente | Geri |
| B | B-6 | Gates de création | en attente | Geri |
| B | B-7 | Critique indépendante du modèle | en attente | Geri |
| C | C-1 | Skills orphelins sans citizen | en attente | Geri |
| C | C-2 | Citizens sans skill | en attente | Geri |
| C | C-3 | Primitives sans consommateur | en attente | Geri |
| C | C-4 | Doublons et homonymies skills/primitives | en attente | Geri |
| C | C-5 | Compteurs à réconcilier (source unique) | en attente | Geri |
| C | C-6 | PRIMUS : primitives manquantes prouvées par usage | en attente | Geri |
| C | C-7 | unified-design : designs à pointer, pas copier | en attente | Geri |
| C | C-8 | Plan de réparation borné chiffré | en attente | Geri |
| D | D-1 | Pilote : 1 skill + 1 citizen + 1 primitive + 1 design, corrélation complète | en attente | Geri |
| D | D-2 | Vérification Muse T0 / ENV0 du pilote (hashes, HEAD) | en attente | Geri |
| D | D-3 | Test orientation méta-gestion par subagents (couvert vs vérifié chiffré) | en attente | Geri |
| D | D-4 | Bilan pilote : ajuster / fusionner / arrêter | en attente | Geri |
| E | E-1 | Synthèse PROUVÉ / ATTESTÉ / DÉCRIT, décisions en attente | en attente | Geri |
| E | E-2 | Proposition suite 30 tâches, aucune création sans GO explicite | en attente | Geri |

---

## Interdictions totales (valables toute la durée du plan)

- Aucune création de skill, citizen, primitive, design, engine sans gate Geri explicite.
- Aucun nouveau registre.
- Aucune modification de dépôt sans GO explicite de Geri.
- Aucun accès réseau, aucun processus résident.
- Aucun test d'orientation auto-validé par le constructeur.

---

## Livrables attendus par phase

| Phase | Livrable |
|-------|----------|
| A | Rapport de cartographie (audit existant) |
| B | Rapport de modèle (modèle de méta-gestion proposé) |
| C | Rapport d'écarts et plan de réparation borné chiffré |
| D | Rapport de pilote (bilan, décision proposée) |
| E | Rapport de clôture (synthèse PROUVÉ / ATTESTÉ / DÉCRIT) |

---

**Plan prêt pour arbitrage Geri. Aucune création n'est effectuée à ce stade.**
