---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xSTRATE_HUB_SOT_CROSSREF_20261215
name: strate-hub-sot-crossref
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Lecture croisée Strate ↔ HUB ↔ SOT avant toute action sur un dépôt — arbitrage canonique via known_repositories.yaml.
trigger: "action sur dépôt, arbitrage doublon inter-strate, validation local_path"
---

# Skill strate-hub-sot-crossref

## Objet
Lier la strate physique (L0–L6), les HUBs thématiques (CHECK HUB, MEMORY HUB, POLE-*) et la SOT (known_repositories.yaml) pour arbitrer le dépôt canonique et détecter les doublons inter-strates.

## Règles obligatoires
- Avant toute action sur un dépôt : lire l'entrée dans `known_repositories.yaml` (ou sous-manifest de la strate)
- Vérifier que `local_path` correspond au chemin physique ciblé
- Vérifier `status: active` et `do_not_create: true`
- Détecter les doublons inter-strates → arbitrer via la SOT comme source de vérité unique
- Migrer les fichiers uniques vers le canonique, archiver/supprimer les redondants (HITL)

## Script
`strate-hub-sot-check.ps1`

## Référence ADR
- Règle : Clone Causal Prevention (sonde topologique)
- Règle : HITL Clone Gate
- Référence ADR : ADR-20260622-001-illegitimate-clone-prevention
