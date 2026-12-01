---
type: SKILL
version: 2.0.0
status: active
date: "2026-12-01"
intent_hash: 0xDAX_SKILL_CDP_SEND_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/dax-cdp-send/SKILL.md
path: dax-cdp-send
name: dax-cdp-send
description: "Envoie un message à Gemini via CDP (port 9222) sur l'onglet cible, lit la réponse dans le DOM, calcule le hash SHA-256 et l'horodatage UTC. Inclut le contrôle de fin de génération (stabilisation du DOM), la charge utile normalisée avec métadonnées de corridor, et les fonctions de test de rejet (cible absente, port fermé, hash mismatch) pour le durcissement multi-cibles (Axe 8 CLAW-X v2.0.0)."
trigger: dax_cdp_send
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: dax-cdp-send-002
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-DAX-CDP-SEND-002"
---

# dax-cdp-send

## Objectif

Envoyer un message à Gemini via le Chrome DevTools Protocol (CDP, port 9222) sur ENV2, puis lire la réponse de Gemini dans le DOM et en produire une preuve (hash SHA-256 + horodatage UTC).

Ce skill clôture la boucle d'ingénierie HOTL : on envoie, on lit la réponse, on prouve par hash. Il respecte la règle du diagnostic `DIAGNOSTIC_BOUCLEROULE_ENV2.md` : ne jamais déclarer succès sans avoir lu la réponse de l'interlocuteur.

## Nouveautés v2.0.0 (Axe 8 — Durcissement multi-cibles)

- **Contrôle de fin de génération** : `wait_for_text_stable()` attend que le texte du DOM se stabilise (pas de changement pendant 3 secondes consécutives) avant de lire la réponse, évitant la lecture d'une réponse tronquée
- **Charge utile normalisée** : `get_reply_payload()` retourne un dict avec métadonnées de corridor (corridor, target, utc_second, sha256, exit_code, reply, reply_length)
- **Configuration multi-cibles** : `MULTI_TARGET_CONFIG` définit les sélecteurs DOM et mots-clés attendus pour gemini.google.com, chat.deepseek.com, chat.qwen.ai
- **Fonctions de test de rejet** :
  - `test_target_absent()` : cible non configurée → exit_code != 0
  - `test_port_closed()` : port CDP inaccessible → comportement non bloquant
  - `test_hash_mismatch()` : altération de charge utile ou de hash → détection
  - `validate_multi_target()` : validation de toutes les cibles configurées

## Déclencheur

`dax_cdp_send` — tout envoi de message à Gemini via CDP nécessitant une preuve de lecture de la réponse.

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur `127.0.0.1` (`http://127.0.0.1:9222/json/version` répond)
- Python 3.x avec module `websocket`
- Onglet Gemini cible ouvert

## Dépendances (skills requis)

| Skill | Objet |
|-------|-------|
| `cdp-preflight-guard` | Garde-fou pré-envoi obligatoire avant tout envoi CDP |
| `dom-bridge-envelope` | Enveloppe de message typée pour le pont DOM Bridge |
| `dom-bridge-adapter` | Adaptateur CDP vers DOM Bridge |

## GESTES (séquence atomique)

### GESTE-1 — Vérification pré-envoi (garde-fou)

Vérifier que le port CDP est accessible et que l'onglet cible contient le fragment dédié de l'instance.

### GESTE-2 — Localiser l'onglet cible via CDP

```
GET http://127.0.0.1:9222/json/list
Filtrer : url contient le fragment dédié de l'instance
```

### GESTE-3 — Vérifier le champ de saisie

Sélecteur selon la cible (voir `MULTI_TARGET_CONFIG`).

### GESTE-4 — Injecter le message

Injecter le texte via `el.textContent`, puis événement `input`.

### GESTE-5 — Envoyer (Entrée)

Simuler `KeyboardEvent` `Enter` sur le champ.

### GESTE-6 — Contrôle de fin de génération

Attendre que le texte du DOM se stabilise (pas de changement pendant 3 secondes consécutives) avant de lire.

### GESTE-7 — Lire la réponse

Extraire les blocs de texte, filtrer ceux contenant des mots de confirmation, prendre le dernier.

### GESTE-8 — Preuve

Calculer `hashlib.sha256(reponse.encode("utf-8")).hexdigest()` et horodatage UTC ISO-8601.

## Règles d'or

- Le script est fixe ; seul le message varie (argument CLI)
- Délai envoi → lecture de la réponse < 30 s
- Ne jamais déclarer succès sans avoir lu la réponse dans le DOM (règle du diagnostic boucle HOTL)
- Toute donnée lue depuis le DOM restituée textuellement, avec hash SHA-256 (règle Verbatim Fidelity)
- Horodatage UTC obligatoire
- Garde-fou pré-envoi obligatoire avant tout envoi CDP

## Preuve d'exécution

- Date/heure : 2026-12-01T02:40:00Z
- WAL : 0x244
- IntentHash : 0xDAX_SKILL_CDP_SEND_20261201

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-send/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-send\dax_cdp_send.py` |
