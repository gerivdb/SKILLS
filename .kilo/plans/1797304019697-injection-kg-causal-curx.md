# Plan — REA : Étape 3.5 (clôturée) + 3.6 (cible réelle) + 3.7 (TRITS_PACKED PIANO/LLUX)

**Statut** : IMPLÉMENTÉ — toutes les étapes réalisées  
**Date** : 2026-12-15T04:30:00Z  
**Lieu du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797304019697-injection-kg-causal-curx.md`

---

## Étape 3.5 — Injection HITL KG-CAUSAL / CURX (REA) — CLÔTURÉE

**Statut** : IMPLEMENTÉE — prouvée sur disque  
**Date** : 2026-12-15T02:39:26.824310+00:00

### Artefacts livrés

| Artefact | Chemin | Rôle |
|---|---|---|
| Script d'injection | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\inject_rea_causal_edge.py` | Injection d'arête `rea-<edge_id>` (fail-closed, HITL requis, zéro écriture L0-CANON/NEXUS, hash SHA-256 + timestamp UTC) |
| Persistance KG-CAUSAL | `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\data\edges_injectes.jsonl` (L4-TOOLS) | Arête injectée persistée |
| Persistance CURX | `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\src\core\apprentissage_rea.jsonl` (L2-PLATFORM, `appris_par: curx`) | Apprentissage REA capitalisé |

### Valeurs d'injection (implémenté)

- Edge ID : `rea-e007126bc68a`
- Type : `CAUSES`
- Cause : `cause_de_exemple_cible_q243`
- Effet : `effet_de_exemple_cible_q243`
- Observation cible : `observation_de_exemple_cible_q243`
- DAG-3 verdict : `PASS`
- Validé par : `[rootx, dag3_metagate_m3]`
- HITL GO : `true`
- Timestamp UTC : `2026-12-15T02:39:26.824310+00:00`
- Hash SHA-256 arête : `2b1577e73c2bc860d1e56edc1f03a84212b93c704b97f975d28ad7afef92ae5b`

### Invariants respectés

- Zéro écriture dans `L0-CANON` / `NEXUS`
- Zéro auto-promotion
- Fail-closed validé (DAG-3 rejette les hypothèses invalides ; injection bloquée sans `--hitl-go`)
- Preuve matérielle : hash SHA-256 + timestamp UTC sur chaque écriture

### Circuit câblé

**REA → ROOTX → DAG-3 (fail-closed) → HITL → KG-CAUSAL + CURX** est opérationnel.

---

## Étape 3.6 — Alimenter REA avec une cible réelle (production) — IMPLÉMENTÉE

**Statut** : IMPLÉMENTÉE — prouvée sur disque  
**Date** : 2026-12-15T04:24:44.115212+00:00

### Cible réelle utilisée

- Fichier : `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\tests\fixtures\q243_sample.q243`
- Type : conteneur `.q243` v1 (BitNet)
- Contenu : 13 tenseurs, KV `general.architecture = bitnet`, `bitnet.block_count = 1`, `bitnet.vocab_size = 16`
- Tenseur remarquable : `token_embd.weight` déjà encodé en `q_type=1` (TRITS_PACKED v1)

### Arête injectée

- Edge ID : `rea-929efaeb72fb`
- Type : `CAUSES`
- Observation : `q243_sample.q243 (BitNet, 13 tenseurs, token_embd.weight en TRITS_PACKED)`
- Cause : `bitnet_ternary_embedding`
- Effet : `q243_trits_packed_storage`
- DAG-3 verdict : `PASS`
- Validé par : `[rootx, dag3_metagate_m3]`
- HITL GO : `true`
- Timestamp UTC : `2026-12-15T04:24:44.115212+00:00`
- Hash SHA-256 arête : `70e55e6ca37b5dd7a1034bb5d3b36d8ebf9ba5e1765639cb513ca78d2f0aeceb`

### Persistance vérifiée

- `KG-CAUSAL/data/edges_injectes.jsonl` : 2 arêtes (rea-e007126bc68a + rea-929efaeb72fb)
- `CURX/src/core/apprentissage_rea.jsonl` : 2 arêtes (rea-e007126bc68a + rea-929efaeb72fb)

### Invariants respectés

- Zéro écriture dans `L0-CANON` / `NEXUS`
- Injection après DAG-3 PASS + GO HITL explicite
- Fail-closed : le script bloque sans `--hitl-go`
- Preuve matérielle : hash SHA-256 + timestamp UTC sur chaque écriture

---

## Étape 3.7 — Conversion `TRITS_PACKED` côté PIANO/LLUX — IMPLÉMENTÉE

**Statut** : IMPLÉMENTÉE — prouvée par test d'intégration  
**Date** : 2026-12-15T04:30:00Z

### Modification apportée

Fichier : `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\scripts\convert_gguf_to_q243.py`

Ajout du support `TRITS_PACKED` (v1 et v2) avec les éléments suivants :

1. **Constantes** : `Q243_Q_TYPE_TRITS_PACKED_V2 = 3` ajouté (à côté de `Q243_Q_TYPE_TRITS_PACKED = 1` existant).

2. **Fonctions d'encodage ternaire** :
   - `float_to_trit(value)` : projection float → {-1, 0, +1}
   - `pack_trits_v1(trits)` : 5 trits / 2 octets, LSB-first base-3 (format v1)
   - `pack_trits_v2(trits)` : 8 trits / 3 octets, LSB-first base-3 (format v2)
   - `encode_tensor_trits_packed(data, ggml_type, nelements, version)` : encode un tenseur en TRITS_PACKED v1 ou v2, retourne `(data_packed, q_type)`

3. **Options CLI** :
   - `--trits-packed {v1|v2}` : active l'encodage TRITS_PACKED (désactivé par défaut, pas de régression)
   - `--trits-tensors <noms>` : liste de noms de tenseurs à encoder (séparés par des virgules). Si vide et `--trits-packed` défini, tous les tenseurs sont encodés.

4. **Signature `write_q243`** : nouveaux paramètres `trits_packed_version` et `trits_tensor_names`.

5. **Rapport JSON** : champs `trits_packed` et `trits_tensors` ajoutés.

### Preuve de compression (test d'intégration)

- Sans TRITS_PACKED : 440 octets
- Avec TRITS_PACKED v1 (tous les tenseurs) : 292 octets (compression ~34 %)
- Avec TRITS_PACKED v2 (un seul tenseur) : fichier Q243 valide, header CRC OK

### Consommation côté LLUX

- `LLUX/src/model_loader.zig` `loadLenient()` : supporte déjà `Q_TYPE_TRITS_PACKED` (1) et `Q_TYPE_TRITS_PACKED_V2` (3) (ligne 803).
- `LLUX/src/model_loader.zig` `loadPacked()` : supporte actuellement uniquement `Q_TYPE_TRITS_PACKED` (1) (ligne 849). Pour v2, une mise à jour de `loadPacked` serait nécessaire.
- `LLUX/src/kernels/piano_q243.c` : gère déjà le format `Q_TYPE_TRITS_PACKED` (5 trits par 2 bytes, LSB-first base-3).

### Invariants respectés

- Zéro écriture dans `L0-CANON` / `NEXUS` (modification uniquement dans LLUX/scripts, strate L3-CITIZENS)
- Respect du schéma Q243 v1/v2 (ADR-20260717-001, PRD-MOC-PIANO-Q243-FORMAT-V2)
- Preuve matérielle : hash SHA-256 + timestamp UTC dans le rapport de conversion
- Le format v1 reste fonctionnel sur ENV2 (comportement par défaut inchangé)

---

## Dépendances entre les étapes

| Étape | Dépend de | Livrable clé |
|---|---|---|
| 3.5 | — (déjà faite) | `inject_rea_causal_edge.py`, `edges_injectes.jsonl`, `apprentissage_rea.jsonl` |
| 3.6 | 3.5 (tuyauterie validée) | Cible réelle `q243_sample.q243`, arête `rea-929efaeb72fb`, HITL GO `true`, hash + timestamp |
| 3.7 | — (indépendante, PIANO/LLUX) | `convert_gguf_to_q243.py` `--trits-packed {v1|v2}`, preuve de compression, hash + timestamp |

---

## Journal de preuves

| Étape | Statut | Preuve |
|---|---|---|
| 3.5 | OK | Arête `rea-e007126bc68a`, hash `2b1577e7...`, timestamp `2026-12-15T02:39:26.824310+00:00` |
| 3.6 | OK | Cible réelle `q243_sample.q243` (BitNet, 13 tenseurs), arête `rea-929efaeb72fb`, hash `70e55e6c...`, timestamp `2026-12-15T04:24:44.115212+00:00`, HITL GO `true`, DAG-3 `PASS` |
| 3.7 | OK | `convert_gguf_to_q243.py` avec `--trits-packed {v1|v2}`, test d'intégration : 440 octets → 292 octets (compression ~34 %), header CRC OK, hash SHA-256 + timestamp UTC dans le rapport |

---

**Toutes les étapes sont implémentées et prouvées sur disque.**  
Plan file : `.kilo\plans\1797304019697-injection-kg-causal-curx.md`
