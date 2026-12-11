---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_QUANTX_COORD_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/quantx-horizontal-coordinator/SKILL.md
---

# Skill - quantx-horizontal-coordinator

## Objectif

Orchestre les agrégats QUANTX (Horizontal Engine) et valide les entrées WAL 0x243 avant leur archivage dans DAX. Fait le lien entre STRAX, MAX et CTULU pour garantir la cohérence des strates M3.

## Déclencheurs

- Nouvelle entrée WAL 0x243 à archiver dans DAX.
- Modification d'un contrat M3SynapticBridge dans une branche provider.
- Divergence détectée entre STRAX et MAX sur une stratum donnée.
- Appel de coordination inter-provider (ex: QWX → Sidekeep-X).

## Entrées

- Données WAL 0x243 (hash SHA-256, timestamp UTC, provider, contenu).
- Configuration des strates STRAX/MAX depuis `manifest.json` de QUANTX.
- État des branches M3 (DEEP-X, GEM-X, QWX, Sidekeep-X).

## Sorties

- Entrée validée dans la table `extensions_m3` de DAX.
- Synapse M3 enregistrée dans la table `m3_synapses` de DAX.
- Alerte de divergence si STRAX/MAX sont incohérents.

## Règles Opérationnelles

### 1. Validation WAL avant archivage

Toute entrée WAL 0x243 doit posséder un hash SHA-256 valide et un horodatage UTC avant d'être inscrite dans DAX. Si le hash est absent ou corrompu, l'entrée est rejetée avec code d'erreur.

### 2. Cohérence STRAX/MAX

Les strates STRAX et MAX doivent être alignées sur le même `intent_hash_registry` et `wal_reference`. Toute divergence déclenche une alerte `STRATUM_MISMATCH`.

### 3. Un fichier par commit

Conformément à la règle d'isolation M3, chaque action de coordination fait l'objet d'un commit isolé dans QUANTX.

## IntentHash

`0xSKILL_QUANTX_COORD_20261128`
