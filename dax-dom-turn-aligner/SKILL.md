---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_DOM_TURN_ALIGNER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-dom-turn-aligner/SKILL.md
path: dax-dom-turn-aligner
name: dax-dom-turn-aligner
description: "Associe chaque reponse DOM extraite au dernier message envoye. Verifie que la reponse lue correspond bien au dernier message envoye (et non a un etat precedent ou tronque), et qu'elle ne laisse pas une question ou instruction sans reponse."
trigger: dax_dom_turn_aligner
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-dom-turn-aligner-001
timestamp: "2026-11-30T06:19:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-DOM-TURN-ALIGNER-001"
---

# dax-dom-turn-aligner

## Objectif

Associer chaque réponse DOM extraite au dernier message envoyé. Vérifier que la réponse lue correspond bien au dernier message envoyé (et non à un état précédent ou tronqué), et qu'elle ne laisse pas une question ou instruction sans réponse.

## Déclencheur

`dax_dom_turn_aligner` — après chaque lecture de réponse DOM, pour confirmer l'alignement entre envoi et réception avant de déclarer la boucle fermée.

## Prérequis

- Dernier message envoyé disponible (texte + horodatage)
- Dernier bloc de réponse DOM lu (texte + hash SHA-256 + UTC)

## GESTES (séquence atomique)

### GESTE-1 — Vérifier l'alignement message → réponse

Vérifier que le dernier bloc texte de la page contient une réponse cohérente avec le dernier message envoyé (présence de mots-clés de confirmation, absence de question en suspens).

### GESTE-2 — Détecter question ou instruction sans réponse

Si le dernier bloc contient une marque de question, d'instruction ou de demande de correction, la boucle n'est pas fermée : lever une alerte et ne pas déclarer succès.

### GESTE-3 — Décision

- Réponse cohérente + pas de question en suspens → boucle fermée, succès
- Réponse absente ou question en suspens → boucle non fermée, alerte

## Règles d'or

- Ne jamais déclarer succès sans avoir lu la réponse complète
- Une question ou instruction en suspens invalide la clôture de la boucle
- L'alignement doit être prouvé, pas déclaré

## Preuve d'exécution

- Date/heure : 2026-11-30T06:19:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_DOM_TURN_ALIGNER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-dom-turn-aligner/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-dom-turn-aligner/dax_dom_turn_aligner.py` |
