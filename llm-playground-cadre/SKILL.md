---
type: SKILL
name: llm-playground-cadre
version: 0.1.0
status: draft
intent_hash: 0xLLM_PLAYGROUND_CADRE_20261202
description: Cadre plusieurs playgrounds LLM (Gemini, Qwen, DeepSeek) via CDP pour obtenir des réponses formatées selon un template avec variables.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\llm-playground-cadre
trigger: cdp, cadre, playground, llm, gemini, qwen, deepseek, format, variable
anti_trigger: push, gh, github_actions
author: kilo
references:
  - ADR-CDPE-CADRE-LLM-20261202
  - rule-dom-empiricism
  - rule-verbatim-fidelity
  - explicit-path-compliance
usage: python frame_playground_llm.py --playground <gemini|qwen|deepseek> --cadre <fichier_cadre.txt> [--out <rapport_json>]
---

# Skill llm-playground-cadre

## Objectif

Cadrer un ou plusieurs playgrounds LLM (Gemini, Qwen, DeepSeek) via CDP Chromium Profil 2 pour obtenir des **réponses formatées selon un template avec variables**.

Chaque playground déclare :
- son ID CDP et son URL
- son sélecteur d'input (zone de saisie)
- son sélecteur de réponse (blocs de message assistant)
- ses variables de cadre spécifiques

## Architecture

```
llm-playground-cadre/
├── SKILL.md                      # Ce fichier
├── cadre_playgrounds.yaml        # Configuration des cibles (playgrounds)
├── frame_playground_llm.py       # Script principal d'envoi/lecture
├── cadre_exemple.txt             # Exemple de cadre avec variables
└── preuves/                      # Rapports d'exécution (générés)
```

## Configuration : cadre_playgrounds.yaml

Déclare chaque playground avec :
- `name` : nom court (gemini, qwen, deepseek)
- `cdp_id` : ID CDP de l'onglet (préfixe 12 chars)
- `url` : URL de la conversation
- `input_selector` : sélecteur CSS de la zone de saisie
- `response_selector` : sélecteur CSS des blocs assistant
- `variables` : variables de cadre supportées
- `status` : active / planned / inactive

## Utilisation

```powershell
# Cadrer Gemini uniquement
python frame_playground_llm.py --playground gemini --cadre cadre_exemple.txt --out preuves/rapport_gemini.json

# Cadrer tous les playgrounds actifs
python frame_playground_llm.py --playground all --cadre cadre_exemple.txt --out preuves/rapport_tous.json
```

## Preuve matérielle

Chaque exécution génère un rapport JSON contenant :
- Hash SHA-256 du cadre envoyé
- Hash SHA-256 de chaque réponse reçue
- Horodatage UTC de l'envoi et de la réception
- Code de sortie CDP
- Sélecteur DOM utilisé (preuve empirique)

## Règles respectées

- `rule-dom-empiricism` : aucun sélecteur supposé, inspection DOM préalable
- `rule-verbatim-fidelity` : texte restitué intégralement avec hash SHA-256
- `explicit-path-compliance` : chemins absolus uniquement
- `git-atomic-commit` : 1 livrable = 1 commit
- BDCP : aucun push, mode local uniquement

## Prévisions d'extension

- DeepSeek : actif, accessible via onglet CDP Gemini (navigation Page.navigate), input `textarea[placeholder="Message à DeepSeek"]` découvert et validé
- Qwen : actif, sélecteurs DOM découverts et validés
- Autres playgrounds : même pattern, nouvelle entrée YAML
- Multi-playground parallèle : `--playground all` séquentiel (prévoir parallélisation ultérieure)
