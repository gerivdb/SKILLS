---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_CDP_SEND_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/dax-cdp-send/SKILL.md
path: dax-cdp-send
name: dax-cdp-send
description: "Envoie un message à Gemini via CDP (port 9222) sur l'onglet dc74e7b18d0c7f05, lit la réponse dans le DOM, calcule le hash SHA-256 et l'horodatage UTC. Script fixe et réutilisable : le message varie via argument CLI, le script ne change pas."
trigger: dax_cdp_send
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-cdp-send-001
timestamp: "2026-11-30T06:05:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-CDP-SEND-001"
---

# dax-cdp-send

## Objectif

Envoyer un message à Gemini (onglet `https://gemini.google.com/u/0/app/dc74e7b18d0c7f05`) via le Chrome DevTools Protocol (CDP, port 9222) sur ENV2, puis lire la réponse de Gemini dans le DOM et en produire une preuve (hash SHA-256 + horodatage UTC).

Ce skill clôture la boucle d'ingénierie HOTL : on envoie, on lit la réponse, on prouve par hash. Il respecte la règle du diagnostic `DIAGNOSTIC_BOUCLEROULE_ENV2.md` : ne jamais déclarer succès sans avoir lu la réponse de l'interlocuteur.

## Déclencheur

`dax_cdp_send` — tout envoi de message à Gemini via CDP nécessitant une preuve de lecture de la réponse.

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur `127.0.0.1` (`http://127.0.0.1:9222/json/version` répond)
- Python 3.x avec module `websocket`
- Onglet Gemini cible ouvert sur `dc74e7b18d0c7f05`

## Usage

```
python dax_cdp_send.py "<message>"
```

Le message passe en argument CLI. Le script est fixe ; seul le message varie.

## GESTES (séquence atomique, < 10 s envoi → lecture)

### GESTE-1 — Localiser l'onglet cible via CDP

```
GET http://127.0.0.1:9222/json/list
Filtrer : url contient dc74e7b18d0c7f05
```

### GESTE-2 — Vérifier le champ de saisie

Sélecteur : `[aria-label="Saisissez un prompt pour Gemini"]` (div.contenteditable).

### GESTE-3 — Injecter le message

Injecter le texte via `el.textContent`, puis événement `input`.

### GESTE-4 — Envoyer (Entrée)

Simuler `KeyboardEvent` `Enter` sur le champ.

### GESTE-5 — Lire la réponse

Attendre jusqu'à 30 s, parcourir le DOM (TreeWalker), extraire les blocs de texte, filtrer ceux contenant des mots de confirmation (OUI, NON, CONFIRM, REÇU, MESSAGE, etc.), prendre le dernier.

### GESTE-6 — Preuve

Calculer `hashlib.sha256(reponse.encode("utf-8")).hexdigest()` et horodatage UTC ISO-8601.

## Règles d'or

- Le script est fixe ; seul le message varie (argument CLI).
- Délai envoi → lecture de la réponse < 10 s.
- Ne jamais déclarer succès sans avoir lu la réponse dans le DOM (règle du diagnostic boucle HOTL).
- Toute donnée lue depuis le DOM restituée textuellement, avec hash SHA-256 (règle Verbatim Fidelity).
- Horodatage UTC obligatoire.

## Preuve d'exécution

- Date/heure : 2026-11-30T06:03:09Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_CDP_SEND_20261130
- Exemple validé : message "Correction : j'ai créé un script fixe dax_cdp_send.py..." → réponse lue, hash `7cfa8fc070c5b13494f15060493ec4a48c7143c3919490c3d5f98f7c1c10a8a3`, UTC `2026-11-30T06:03:09.686932+00:00`, délai envoi→lecture 3158 ms.

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-send/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-send/dax_cdp_send.py` |
| Copie opérationnelle | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_cdp_send.py` |
