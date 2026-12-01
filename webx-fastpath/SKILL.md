---
type: SKILL
name: webx-fastpath
version: "1.0.0"
status: active
date: "2026-11-27"
intent_hash: 0xWEBX_FASTPATH_DAX_NAVIGATOR_20261127
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/webx-fastpath/SKILL.md
path: skills\\webx-fastpath
description: "Fastpath CLI WEBX pour Kilocode : point d'entrée unique (webx.ps1) pour interagir avec Chromium Profil 2 (CDP 9222, BDCP fermé) et résoudre les skills via DAX. Verbes : status, tabs, find, cockpit, proof, help."
triggers: ["webx", "cdp", "chromium", "profil 2", "onglet", "tab", "extension", "naviguer", "gemini", "dom", "scrape", "sovereign", "status", "proof"]
anti_triggers: []
---

# Skill webx-fastpath — Fastpath CLI WEBX pour Kilocode

## Objet

Fournir un point d'entrée unifié et mémorisable pour interagir avec Chromium Profil 2 (CDP 9222, BDCP fermé) et résoudre les skills via le moteur d'orientation DAX. Évite à Kilocode de générer des scripts inline ad hoc pour toute action de navigation ou d'extraction DOM.

## Fichier d'implémentation

`D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilo\scripts\webx.ps1`

## Verbes supportés

| Verbe | Action | Exemple |
|-------|--------|---------|
| `status` | État CDP 9222, version Chrome, profil, BDCP | `webx.ps1 status` |
| `tabs` | Liste les onglets Chromium ouverts | `webx.ps1 tabs` |
| `find <intention>` | Résout une intention via DAX → skill + commande canonique | `webx.ps1 find "accéder à chromium"` |
| `cockpit <args>` | Relais vers chromium_cdp_cockpit.py | `webx.ps1 cockpit reload --id <ID>` |
| `proof <skill> <file>` | Génère un bloc JSON WAL 0x243 (hash SHA-256, UTC) | `webx.ps1 proof webx-fastpath .kilo/scripts/webx.ps1` |
| `help` | Aide intégrée | `webx.ps1 help` |

## Invariants

- **BDCP** : clapet fermé, `127.0.0.1:9222` uniquement, aucun port externe.
- **Skill-first** : consulter DAX avant tout script inline.
- **Zéro `--no-verify`** : pre-commit natif doit passer (exit 0).
- **Preuve fraîche** : hash SHA-256 recalculé sur disque, horodatage UTC frais.

## Lien symbolique

`.kilocode/skills/webx-fastpath` → `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\webx-fastpath`

## Référence

- **IntentHash** : `0xWEBX_FASTPATH_DAX_NAVIGATOR_20261127`
- **Dépôt** : gerivdb/SKILLS (L4-TOOLS)
