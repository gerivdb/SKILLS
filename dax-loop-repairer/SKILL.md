---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPAIRER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-repairer/SKILL.md
path: dax-loop-repairer
name: dax-loop-repairer
description: "Répare les boucles d'ingénierie incomplètes : relance la lecture de la réponse manquante, corrige les déclarations de succès prématurées, brise les cycles infinis de même message sur ENV2."
trigger: dax_loop_repairer
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-repairer-001
timestamp: "2026-11-30T06:31:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPAIRER-001"
---

# dax-loop-repairer

## Objectif

Réparer les boucles d'ingénierie incomplètes sur ENV2 :
1. Relire la réponse de l'interlocuteur dans le DOM quand un envoi a eu lieu sans lecture
2. Annuler/corriger toute déclaration de succès ou "boucle fermée" sans preuve de lecture DOM
3. Briser les cycles infinis : même message envoyé plusieurs fois sans progression

## Déclencheur

`dax_loop_repairer` — après détection d'une rupture par `dax-loop-rupture-detector`, pour réparer automatiquement.

## Prérequis

- Chromium lancé avec CDP port 9222 sur ENV2
- Onglet cible ouvert (Gemini par défaut)
- Scripts de capture et de lecture DOM disponibles

## GESTES (séquence atomique)

### GESTE-1 — Relire la réponse manquante

Quand un envoi a eu lieu sans lecture, se reconnecter au CDP de l'onglet cible, extraire le dernier bloc de réponse dans le DOM, calculer hash SHA-256 + UTC.

### GESTE-2 — Corriger déclaration prématurée

Remplacer toute déclaration de succès sans preuve par une déclaration conditionnelle en attente de lecture, jusqu'à ce que la preuve soit produite.

### GESTE-3 — Briser le cycle infini

Quand le même message est détecté N fois sans réponse différente, stopper l'envoi, alerter, et ne reprendre qu'après intervention ou changement de message.

## Règles d'or

- Une réparation doit toujours produire une preuve (hash SHA-256 + UTC) ou échouer explicitement
- Ne jamais déclarer "réparé" sans preuve de lecture effective
- Un cycle infini brisé doit être journalisé avec le message répétitif

## Preuve d'exécution

- Date/heure : 2026-11-30T06:31:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPAIRER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repairer/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repairer/dax_loop_repairer.py` |
