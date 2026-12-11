---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_DOM_FULL_READER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-dom-full-reader/SKILL.md
path: dax-dom-full-reader
name: dax-dom-full-reader
description: "Extrait le texte integrale du dernier bloc de reponse dans le DOM d'une page Gemini/DeepSeek/Qwen via CDP (port 9222). Retourne le texte complet, pas un fragment tronque, avec hash SHA-256 et horodatage UTC."
trigger: dax_dom_full_reader
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-dom-full-reader-001
timestamp: "2026-11-30T06:18:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-DOM-FULL-READER-001"
---

# dax-dom-full-reader

## Objectif

Extraire le texte intégral du dernier bloc de réponse dans le DOM d'une page de conversation (Gemini, DeepSeek, Qwen) via CDP. Le skill retourne le texte complet, pas un fragment tronqué, avec hash SHA-256 et horodatage UTC pour preuve d'intégrité.

## Déclencheur

`dax_dom_full_reader` — avant toute déclaration de succès après envoi de message via CDP, pour vérifier que la réponse de l'interlocuteur a bien été lue en entier.

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur `127.0.0.1`
- Python 3.x avec module `websocket`
- Onglet cible ouvert

## GESTES (séquence atomique, < 10 s envoi → lecture)

### GESTE-1 — Localiser l'onglet cible via CDP

```
GET http://127.0.0.1:9222/json/list
Filtrer : type == "page" ET url contient le fragment cible
```

### GESTE-2 — Extraire le texte complet du dernier bloc réponse

Utiliser un TreeWalker DOM pour collecter tous les nœuds texte du corps de page, filtrer ceux de longueur > 10 caractères, et retourner le dernier bloc significatif (réponse de l'interlocuteur).

### GESTE-3 — Calculer le hash et l'horodatage

Calculer `hashlib.sha256(reponse.encode("utf-8")).hexdigest()` et horodatage UTC ISO-8601.

## Règles d'or

- Retourner le texte COMPLET, pas un fragment tronqué (ex: pas seulement "La lecture est confirmee par")
- Hash SHA-256 du texte brut lu (règle Verbatim Fidelity)
- Horodatage UTC obligatoire
- Si aucun bloc de réponse n'est trouvé, lever une erreur (pas de fausse clôture)

## Preuve d'exécution

- Date/heure : 2026-11-30T06:18:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_DOM_FULL_READER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-dom-full-reader/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-dom-full-reader/dax_dom_full_reader.py` |
