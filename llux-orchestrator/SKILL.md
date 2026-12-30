---
name: llux-orchestrator
description: Orchestre le cycle de vie de llux.exe (démarrage, santé, génération, arrêt) avec preuve matérielle SHA-256 + timestamp UTC sur ENV2. Déclare le citoyen VEX llux-inference-citizen, exécute les primitives M3 et génère une preuve à chaque action.
tools: [Read, Edit, Bash]
---

# Skill L4 — llux-orchestrator

## Rôle
Orchestre le cycle de vie du moteur d'inférence LLM natif LLUX sur ENV2 (dual Xeon E5620, SSE4.2, CPU-only, pas d'AVX2, pas de WSL2). Le skill interagit avec le citoyen VEX `llux-inference-citizen`, exécute les primitives M3 (`m3.llux.load`, `m3.llux.health`, `m3.llux.generate`, `m3.llux.stop`, `m3.llux.proof`) et génère une preuve matérielle SHA-256 + timestamp UTC à chaque action (invariante I-2).

## Actions

### start
Démarre l'instance LLUX via le citoyen VEX.
- Invoque `scripts/llux_preflight.ps1` (vérification port 47000, processus, modèle, lock git)
- Déclare/démarre le citoyen VEX `llux-inference-citizen` (commande `llux.exe --model models\ggml-model-i2_s.q243 --http --port 47000 --max-tokens 512 --temperature 0.0`)
- Génère une preuve matérielle via `scripts/proof_material.ps1`

### health
Vérifie la santé de l'instance LLUX.
- GET `http://127.0.0.1:47000/v1/health`
- Vérifie l'ancrage regex `^\{.*"status":"healthy".*\}$` (invariante I-8)
- Génère une preuve matérielle

### generate
Génère des tokens via l'API HTTP LLUX.
- POST `http://127.0.0.1:47000/v1/chat/completions`
- Vérifie la réponse (rôle assistant, contenu généré)
- Génère une preuve matérielle

### stop
Arrête l'instance LLUX et libère le verrou VEX.
- Arrête le citoyen VEX `llux-inference-citizen`
- Libère le fichier de verrou `.kilo\locks\llux-inference-citizen.lock`
- Génère une preuve matérielle finale

### ragx
Intégration RAGX : génère une réponse augmentée via l'API HTTP LLUX.
- Invoque `scripts/ragx_inference.ps1` (lecture contexte, appel POST /v1/chat/completions, écriture WAL RAGX)
- Génère une preuve matérielle via `scripts/proof_material.ps1`

## Invariants respectés

| ID | Invariant | Application |
|----|-----------|-------------|
| I-1 | Absence de cycle (KEEL) | `scripts/keel_verify.ps1` invoqué avant toute procédure M3 |
| I-2 | Preuve matérielle SHA-256 + timestamp UTC | `scripts/proof_material.ps1` à chaque action |
| I-3 | Fail hard sur dépendance manquante | Arrêt immédiat si binaire ou modèle absent |
| I-5 | Intégrité homologique CUBE-A | Vérifiée dans `m3_synapse_engine.zig` avant émission |
| I-6 | BDCP : port local 127.0.0.1:47000 uniquement | Aucun accès réseau externe |
| I-7 | Fluidité pre→routine→post | Structure du loop LOOPX `scripts/loopx_llux_inference.ps1` |
| I-8 | Ancrage regex `^` | Vérification des réponses santé/génération |

## Preuve matérielle attendue

Chaque action génère un fichier dans `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\logs\proofs\proof-<timestamp>.json` avec :
- `targetId` : `llux-inference-citizen`
- `sha256` : hash SHA-256 de la sortie
- `timestamp_utc` : ISO-8601 UTC
- `skill` : `llux-orchestrator`
- `citizen` : `llux-inference-citizen`
- `url_fragment` : `http://127.0.0.1:47000/v1/health` ou `/v1/chat/completions`

## Dépendances

- `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` : déclaration du citoyen `llux-inference-citizen` (T-1)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\scripts\llux_preflight.ps1` : pré-lancement (T-2)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\src\m3_primitives.zig` : primitives M3 (T-3)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\src\m3_procedure_compiler.zig` : compilateur de procédure (T-4)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\src\m3_meta_procedure_engine.zig` : moteur d'exécution (T-5)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\src\m3_synapse_engine.zig` : synapses inter-citoyens (T-6)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\scripts\keel_verify.ps1` : vérification absence de cycle (T-7)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\scripts\proof_material.ps1` : preuve matérielle (T-8)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX\scripts\loopx_llux_inference.ps1` : loop d'inférence continu (T-10)
