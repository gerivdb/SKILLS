---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_REPEATABILITY_TEST_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-repeatability-test/SKILL.md
path: dax-repeatability-test
name: dax-repeatability-test
description: "Exécute N captures CDP successives sur le même onglet Gemini et compare les hashs DOM pour détecter les boucles stériles ou les variations inattendues. Test de non-régression systématique avant tout commit DAX."
trigger: dax_repeatability_test
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-repeatability-test-001
timestamp: "2026-11-30T06:07:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-REPEATABILITY-TEST-001"
---

# dax-repeatability-test

## Objectif

Exécuter N captures CDP successives sur le même onglet cible (Gemini, DeepSeek, Qwen) et comparer les hashs DOM pour détecter :
- les boucles stériles (DOM identique, pas de progression)
- les variations inattendues (DOM dynamique, streaming en cours)

Sert de test de non-régression systématique avant tout commit DAX sur le registre des événements de conversation (WAL 0x243).

## Déclencheur

`dax_repeatability_test` — validation de répétabilité des captures CDP avant validation d'un registre DAX.

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur `127.0.0.1`
- Python 3.x avec module `websocket`
- Onglet cible ouvert (Gemini par défaut)

## Usage

```
python dax_repeatability_test.py <nb_essais> <fragment_url>
```

Exemple : `python dax_repeatability_test.py 5 gemini.google.com`

## GESTES (séquence atomique)

### GESTE-1 — Localiser l'onglet cible via CDP

```
GET http://127.0.0.1:9222/json/list
Filtrer : type == "page" ET url contient <fragment>
```

### GESTE-2 — Exécuter N captures successives

Pour chaque essai (1..N) :
1. Se connecter au WebSocket CDP de l'onglet
2. Extraire `document.body.outerHTML`
3. Calculer `hashlib.sha256(dom.encode("utf-8")).hexdigest()`
4. Enregistrer timestamp UTC et longueur DOM
5. Attendre 2s entre essais

### GESTE-3 — Analyser la répétabilité

- Si 1 hash unique → DOM stable (pas de boucle stérile détectée sur cette période)
- Si plusieurs hashs uniques → DOM varie (streaming ou contenu dynamique)
- Si 0 hash valide → échec de capture

## Règles d'or

- Délai de 2s entre essais pour laisser le DOM se stabiliser
- Hash SHA-256 du DOM brut verbatim (règle Verbatim Fidelity)
- Horodatage UTC pour chaque essai
- Rapport écrit sur disque dans `dax_captures/dax_repeatability_<timestamp>.json`

## Preuve d'exécution

- Date/heure : 2026-11-30T05:08:27Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_REPEATABILITY_TEST_20261130
- Exemple validé : 5/5 essais sur Gemini, 2 hashs uniques (DOM dynamique, pas de boucle stérile)

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-repeatability-test/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-repeatability-test/dax_repeatability_test.py` |
| Copie opérationnelle | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_repeatability_test.py` |
