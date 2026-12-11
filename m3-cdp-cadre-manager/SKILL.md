---
type: SKILL
name: m3-cdp-cadre-manager
version: 0.1.0
status: active
intent_hash: 0xM3_CDP_CADRE_MANAGER_20261202
description: Gestionnaire de cadre CDP M3 : encapsule l'exécution bornée de llm-playground-cadre sur CDP 127.0.0.1:9222 (Profil 2). Chaque invocation génère un cadre_capture avec raw_text, utc et response_sha256.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-cdp-cadre-manager
trigger: cdp, cadre, playwright, profile2, invocation, bounded
anti_trigger: push, gh, github_actions, remote, headless, temp_profile
author: kilo
references:
  - rule-dom-empiricism
  - rule-chromium-profile2-launch
  - explicit-path-compliance
usage: python m3_cdp_cadre_manager.py --cadre_invocation <session_id,playground,prompt_sha256> --out <cadre_capture_json>
---

# Manager M3 — CDP Cadre Manager

## Rôle unique
Encapsuler l'exécution bornée de llm-playground-cadre sur CDP 127.0.0.1:9222 (Profil 2). Chaque invocation génère un cadre_capture avec raw_text, utc et response_sha256.

## Interface d'entrée / sortie
- Entrée : `cadre_invocation` (session_id, playground, prompt_sha256)
- Sortie : `cadre_capture` (raw_text, utc, response_sha256)

## Traçabilité WAZAA & preuve
Émet L4-TOOLS/SKILLS/shard.{playground} après calcul hashlib.sha256 local.

## Fichiers
- `SKILL.md` : ce document
- `m3_cdp_cadre_manager.py` : script d'exécution (à créer)
- `cadre_runner.py` : runner avec gestion du timeout et plafond de 3 essais (tâche 25)

## Règles respectées
- `rule-dom-empiricism` : sélecteurs DOM découverts, jamais supposés
- `rule-chromium-profile2-launch` : lancement obligatoire via launch_profile2.ps1
- `explicit-path-compliance` : chemins absolus uniquement
