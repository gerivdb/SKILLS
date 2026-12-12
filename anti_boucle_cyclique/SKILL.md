---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xANTI_BOUCLE_CYCLIQUE_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/anti_boucle_cyclique/SKILL.md
path: anti_boucle_cyclique
name: anti_boucle_cyclique
description: "Détecteur autopoïétique de boucle cyclique pour opérations CDP. Compteur de récurrence par clé (cible + action + sélecteur_DOM + résultat), seuil de déclenchement configurable (défaut 3 sur ENV2), arrêt forcé avec exit_code != 0 quand le seuil est atteint, réinitialisation si le résultat diffère, journalisation UTC à la seconde, hash SHA-256 de la chaîne de tentatives."
trigger: anti_boucle_cyclique
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: anti_boucle_cyclique-001
timestamp: "2026-12-01T04:11:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-ANTI_BOUCLE_CYCLIQUE-001"
---

# anti_boucle_cyclique

## Objectif

Détecter autopoïétiquement une boucle d'erreur cyclique pour opérations CDP (injection de prompt, extraction de réponse, exploration DOM, ouverture d'onglet) afin d'éviter la saturation du CPU/RAM et du canal CDP (port 127.0.0.1:9222, Profil 2, ENV2).

Une boucle cyclique se produit lorsqu'une même opération est répétée N fois avec le même résultat, sans progression.

## Déclencheur

anti_boucle_cyclique — toute opération CDP répétitive (injection de prompt, extraction de réponse, exploration DOM, ouverture d'onglet).

## Prérequis

- Python 3.x
- Sans dépendance réseau, sans AVX2, sans Hyper-Threading, sans WSL2 (compatible dual Xeon E5620)

## Mécanisme de détection

### Clé de récurrence

Une clé est constituée de : `cible | action | sélecteur_DOM | hash_du_resultat`.

### Compteur de récurrence

Le compteur est incrémenté à chaque tentative identique avec le même résultat. Il est réinitialisé à 1 si :
- Le résultat diffère (progression détectée)

### Seuil de déclenchement

Sur ENV2 (dual Xeon E5620, polling DOM lent) : **max_attempts = 3**.

3 tentatives identiques consécutives sans progression → boucle détectée → arrêt forcé avec `exit_code != 0`.

### Sortie

- Boucle non détectée : `exit_code == 0`
- Boucle détectée : `exit_code != 0` (arrêt forcé, aucun envoi silencieux)

## API

```python
from anti_boucle_cyclique import AntiBoucleCyclique, detect_cycle

detector = AntiBoucleCyclique(max_attempts=3)

# Avant chaque tentative CDP
if detector.check("claw_inject_dom_bridge|#clawx-dombridge-kilo2|hash_du_prompt", resultat):
    # Boucle détectée -> arrêt forcé, exit_code != 0
    raise SystemExit(1)

# Après exécution réussie (progression détectée)
# Le compteur est automatiquement réinitialisé si le résultat change
```

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\anti_boucle_cyclique\SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo-clawx-v2\chrome-ext-clawx\anti_boucle_cyclique.py` |
