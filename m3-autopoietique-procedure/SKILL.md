# Skill: m3-autopoietique-procedure

## Description
Procédure d'industrialisation autopoïétique des réflexions procédurales M3. Toute réflexion, tout scénario, tout script d'accès ou d'injection doit être transformé immédiatement en skill versionné (repo SKILLS), citizen déclaré (repo L3-CITIZENS) et procédure M3 documentée. Rien ne reste éphémère. Rien ne reste dans un dossier Temp.

## Déclencheur
Toute mention de : 'autopoietique', 'industrialisation', 'm3 procedurale', 'durable', 'reproductible', 'skill', 'citizen', 'm3 primitives', 'm3 branch', 'm3 tree', 'm3 synapse', 'm3 loops', 'm3 auto-chainer', 'm3 intent-latch', 'm3 gate-suppressor', 'm3tree', '4 regles d'or', 'wal', 'seal'.

## Référence globale
- **Repo skills** : `D:\DO\WEB\TOOLS\SKILLS` (gerivdb/SKILLS, versionné)
- **Repo citizens** : `D:\DO\WEB\TOOLS\L3-CITIZENS` (gerivdb/L3-CITIZENS, versionné)
- **Repo ENV3** : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo` (gerivdb/ENV3-repo)
- **Repo GOST** : `D:\DO\WEB\TOOLS\L0-CANON\GOST` (gerivdb/GOST)
- **Repo WEBX** : `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX` (gerivdb/WEBX)

## Primitives M3 mobilisées

| Primitive | Rôle |
|-----------|------|
| M3 Synapse | Rapport de transition ENV3 → ENV2, WAL 0x243, F=0.0, H=0.0 |
| M3 Branch | Branche isolée d'exécution, pointeurs Merkle, merge par CHECK/G-PROOF |
| M3 Tree | Topologie fractale des connaissances, indexation SSoT |
| M3TREE | Principe de réversibilité (allumé/éteint), règle d'or, transitions obligatoires |
| M3 Loops | Détection de saturation (LOOP_SATURATED si pas de preuve de progression) |
| m3-auto-chainer | Transition auto post-scaffold sans repasser par l'utilisateur |
| m3-intent-latch | Verrou d'intention séquentielle, interdit l'état COMPLETED tant que stack non vide |
| m3-gate-suppressor | Garde-fou contre les questions redondantes (REJECT_QUESTION / ALLOW_ESCALATION) |
| 4 Règles d'Or | Ancrage topologique, traversée synaptique, scellement WAL, invariant ALLUMÉ |

## Règle d'or autopoïétique (checklist post-action)

Après chaque action, vérifier :
- [ ] Le skill existe-t-il dans `D:\DO\WEB\TOOLS\SKILLS\` ?
- [ ] Le citizen existe-t-il dans `D:\DO\WEB\TOOLS\L3-CITIZENS\` ?
- [ ] Le script canonique existe-t-il dans un repo versionné ?
- [ ] Le hash SHA-256 est-il calculé et enregistré ?
- [ ] La procédure est-elle reproductible depuis n'importe quel shard ?

## Procédure d'accès CDP 9222 (vrai profil 2 authentifié)

Voir skill `cdp-qwen-injection` et script `inject_qwen_m3.py`.

## Scénarios LLM externes (S1→S8)

Voir `M3-REFLEXION-PROCEDURALE-SCENARIOS-GOST.md`.

## Conflit de nom BDCP (S6)

ADR-001 : Renommer "BDCP Gateway Manager" en **MODE_FURTIF**. Réserver "BDCP" exclusivement au protocole réseau (localhost:18000).

## IntentHash
`0xSKILL_M3_AUTOPOIETIQUE_PROCEDURE_20261122`

## Version
1.0.0
