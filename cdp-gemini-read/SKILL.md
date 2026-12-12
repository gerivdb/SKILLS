---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_GEMINI_READ_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-read/SKILL.md
---

# Skill - cdp-gemini-read

## Objectif

Lire le DOM d'une conversation Gemini ouverte via CDP natif (port 9222), extraire la réponse d'ENV3 (après le marqueur "Gemini a dit"), et produire une preuve brute : hash SHA-256 du texte, timestamp UTC, longueur en caractères.

## Déclencheur

Toute mention de : 'lire reponse gemini', 'lire DOM gemini', 'preuve brute gemini', 'hash sha256 gemini', 'lecture conversation gemini'.

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte (`cdp-gemini-discover`).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Preuve fraîche** : le hash SHA-256 est recalculé sur le texte brut actuel au moment de la lecture (jamais copié-collé d'une exécution précédente).
- **Marqueur de réponse** : extraire le texte après "Gemini a dit" pour isoler la réponse d'ENV3.
- **Règle non-subchain** : aucune assertion `includes()` sur le contenu brut pour la validation.

## Entrées

- `WS_URL` : URL WebSocket de la cible CDP
- `wait_seconds` : secondes d'attente avant la lecture (défaut 20)
- Bibliothèques : `websockets`, `json`, `asyncio`, `hashlib`, `datetime`

## Procédure

1. Se connecter en WebSocket à `WS_URL`
2. Attendre `wait_seconds` secondes (laisser le temps à ENV3 de répondre)
3. Évaluer `document.body.innerText` pour lire le DOM
4. Extraire le texte après le marqueur "Gemini a dit"
5. Calculer le hash SHA-256 sur le texte brut
6. Générer un timestamp UTC ISO-8601
7. Retourner : timestamp, hash SHA-256, longueur, texte brut

## Sortie

```
=== PREUVE BRUTE ENV3 ===
Timestamp UTC : 2026-11-24T00:35:59Z
Hash SHA-256  : 20409e4f563e6a12b74e4cbadd4d8252b1e4458b8d9931b814cd7159f27fad5c
Longueur      : 1901 caractères

=== TEXTE BRUT ==>
<texte de la réponse ENV3>
```

## Références

- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\rule-proof-recalculation.md`
- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\rule-verbatim-fidelity.md`
- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\skill-citizen-prealable.md`

## IntentHash

`0xSKILL_CDP_GEMINI_READ_20261124`

## Version

1.0.0
