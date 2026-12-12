---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xCYCLIC_ERROR_DETECTOR_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/cyclic-error-detector/SKILL.md
path: cyclic-error-detector
name: cyclic-error-detector
description: "Détecteur autopoïétique d'erreur cyclique pour opérations DOM répétitives via CDP. Compteur de récurrence par clé (cible + action + sélecteur), seuil de déclenchement configurable (défaut 4 sur ENV2), arrêt forcé avec exit_code != 0 quand le seuil est atteint, réinitialisation si cible ou résultat change, journalisation UTC à la seconde, hash SHA-256 de la chaîne de tentatives."
trigger: cyclic_error_detector
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: cyclic-error-detector-001
timestamp: "2026-12-01T03:15:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-CYCLIC-ERROR-DETECTOR-001"
---

# cyclic-error-detector

## Objectif

Détecter autopoïétiquement une boucle d'erreur cyclique avant qu'elle ne sature le CPU/RAM et le canal CDP (port 127.0.0.1:9222, Profil 2, ENV2).

Une boucle cyclique se produit lorsqu'une même opération DOM est répétée N fois avec le même résultat, sans progression (ex: exploration récursive d'un bouton introuvable, création répétée d'onglets, scan DOM sans critère d'arrêt).

## Déclencheur

`cyclic_error_detector` — toute opération DOM répétitive via CDP (injection de prompt, extraction de réponse, exploration/sélection DOM, ouverture d'onglet).

## Prérequis

- Python 3.x
- Pas de dépendance réseau, sans AVX2, sans Hyper-Threading, sans WSL2 (compatible dual Xeon E5620)

## Mécanisme de détection

### Compteur de récurrence

Une clé est constituée de : `cible + action + sélecteur_DOM`.

Le compteur est incrémenté à chaque tentative identique avec le même résultat. Il est réinitialisé à 1 si :
- La cible change, ou
- Le résultat diffère (progression détectée)

### Seuil de déclenchement

Sur ENV2 (dual Xeon E5620, polling DOM lent) : **max_attempts = 4**.

4 tentatives identiques consécutives sans progression → boucle détectée → arrêt forcé avec `exit_code != 0`.

Sur une action de création d'onglet ou de mutation à effet de bord : **3 tentatives identiques consécutives** maximum.

### Sortie

- Boucle non détectée : `exit_code == 0`
- Boucle détectée : `exit_code != 0` (arrêt forcé, aucun envoi silencieux)

## Intégration

### Appel explicite (recommandé par Gemini)

Le `cyclic_error_detector.check()` est appelé **explicitement** par chaque opération DOM répétitive :
- `inject_prompt_via_dom_bridge` (dom_bridge_adapter.py)
- `extract_response_via_dom_bridge` (dom_bridge_adapter.py)
- Toute future opération DOM répétitive

**Il n'est PAS invoqué dans `verify_pre_send()`** car celui-ci a un rôle strict : contrôler l'identité de la cible/fragment avant l'envoi. Lier la détection de boucle à la clé `cible + action + sélecteur + résultat` garde les responsabilités séparées.

### Persistance

- **Mémoire vive** : état courant du compteur (clé -> signature_résultat, compteur) pendant l'exécution courante. Évite la latence disque d'ENV2 à chaque micro-poll.
- **Journal WAL** : écriture uniquement à l'arrêt forcé (`exit_code != 0`) ou à la clôture de passe, avec horodatage UTC à la seconde et hash SHA-256.

## API

```python
from cyclic_error_detector import CyclicErrorDetector

detector = CyclicErrorDetector(max_attempts=4)

# Avant chaque tentative DOM
if detector.check("gemini.google.com|inject_prompt|[aria-label='Titre']", result_hash):
    # Boucle détectée -> arrêt forcé, exit_code != 0
    raise SystemExit(1)

# Après exécution réussie (progression détectée)
# Le compteur est automatiquement réinitialisé si le résultat diffère
```

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cyclic-error-detector/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo-clawx-v2\chrome-ext-clawx\cyclic_error_detector.py` |
