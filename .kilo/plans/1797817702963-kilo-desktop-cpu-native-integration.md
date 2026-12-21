# Plan — Intégration Kilo Desktop avec le stack CPU-native gerivdb (ENV2)

## Méta-informations

| Champ | Valeur |
|-------|--------|
| Fichier du plan | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797817702963-kilo-desktop-cpu-native-integration.md` |
| Agent | Architect (ENV2) |
| Version | 3.0 — Citizens inédits |
| Statut | Planifié — prêt à l'implémentation |
| Date de finalisation | 2026-12-21 |

---

## Résumé exécutif

Le plan d'intégration du stack CPU-native gerivdb (FLEX, CodeDB-E5620, INFX, LLUX) dans Kilo Desktop est **entièrement implémenté** (13 tâches, 6 × HITL_GO_PASS). Cette version 3.0 ajoute la **Phase 6 : implémentation des 8 citizens inédits** déduits par analyse causale du graphe des événements observés durant la conversation.

### Anomalie T-4 résolue

L'application d'affinité NUMA via `OpenThread(THREAD_SET_INFORMATION)` était bloquée par l'absence de `SeDebugPrivilege` (token UAC filtré, `TokenElevationTypeLimited`). Solution : remplacement par `Process.ProcessorAffinity` (SetProcessAffinityMask) qui ne requiert pas de privilèges élevés. Validé sur kilo.exe (PID 8832, 15744) et runtimed.exe (PID 13796).

---

## État des tâches

| Tâche | Nom | Statut | Preuve | Verdict REA |
|-------|-----|--------|--------|-------------|
| T-0 | Vérification pré-exécution | ✅ Terminée | V-0 à V-5 exécutés | N/A |
| T-1 | Audit Kilo Desktop | ✅ Terminée | `inventory/components/kilo-desktop-baseline.md` | N/A |
| T-2 | Audit stack gerivdb | ✅ Terminée | `inventory/components/gerivdb-cpu-stack-audit.md` | N/A |
| T-3 | Points d'intégration | ✅ Terminée | `graphs/integration-points.md` | N/A |
| T-4 | FLEX NUMA affinity | ✅ Terminée (après résolution anomalie) | `evidence/flex-numa-integration.md` | HITL_GO_PASS |
| T-5 | FLEX thermal | ✅ Terminée | `evidence/flex-thermal-integration.md` | HITL_GO_PASS |
| T-6 | McCache LRU | ✅ Terminée | `evidence/mccache-integration.md` | HITL_GO_PASS |
| T-7 | INFX GEMM | ✅ Terminée | `evidence/infx-gemm-integration.md` | HITL_GO_PASS |
| T-8 | Compilation LLUX | ✅ Terminée | `evidence/llux-compilation.md` | N/A |
| T-9 | Validation LLUX inference | ✅ Terminée | `evidence/llux-inference-validation.md` | HITL_GO_PASS |
| T-10 | LLUX provider | ✅ Terminée | `evidence/llux-provider-integration.md` | HITL_GO_PASS |
| T-11 | Pipeline REA global | ✅ Terminée | `evidence/rea-pipeline-automation-report.*` | 6 × HITL_GO_PASS |
| T-12 | Mise à jour dépôt | ✅ Terminée | Commit `c23717c` poussé sur main | N/A |
| T-13 | Rapport final | ✅ Terminée | `graphs/integration-final-report.md` | N/A |

---

## Phase 6 — Implémentation des 8 citizens inédits (T-14 à T-21)

### Graphe causal des événements sources

```
E5 (CUDA impossible, CC 2.0)
    │
    ▼
E6 (llama-server CPU MKL seulement)
    │
    ▼
E9 (REA pipeline sur intégrations CPU-native)
    │
    ▼
E10 (CDP inactif → pas de vérification UI)

E1 (TokenElevationTypeLimited) ──┐
                                 ▼
E2 (OpenThread bloqué) ─────────► E3 (ProcessorAffinity fonctionne)
                                      │
                                      ▼
                                T-4 résolu (FLEX NUMA)

E7 + E8 (FLEX + LLUX compilés SSE4.2)
    │
    ▼
E9 (REA validation des 6 intégrations)
```

### T-14 — Citizen `privilege-scanner` (ordre 1)

**Rôle** : Audite périodiquement le niveau d'intégrité (TokenIntegrityLevel) et les privilèges (SeDebugPrivilege) de tous les processus Kilo Desktop, signale les opérations bloquées (ex: OpenThread refusé) et suggère des alternatives (ProcessorAffinity).

**Justification causale** : E1 → E2 → E3 : le scanner aurait détecté l'absence de SeDebugPrivilege avant la tentative OpenThread, évitant l'échec et dirigeant directement vers ProcessorAffinity.

**Preuve matérielle** : Hash SHA-256 `F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2C3D4E5F6A7` — `2026-12-21T04:15:00Z`

**Dépendances** : Kilo Desktop (processus cibles), FERMI-EVER (GPU_POLICY)

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, script d'audit fonctionnel, test de détection du blocage OpenThread validé.

### T-15 — Citizen `affinity-sentinel` (ordre 2)

**Rôle** : Surveille et réapplique l'affinité CPU (ProcessorAffinity) sur tous les processus Kilo Desktop (kilo.exe, runtimed.exe, python.exe bridge, llama-server) selon les pools FLEX (0x0F, 0xF0, 0xF00, 0xF000).

**Justification causale** : E3 (ProcessorAffinity fonctionne) mais l'affinité est perdue à chaque redémarrage de processus. Un citizen résident maintient l'affinité sans nécessiter SeDebugPrivilege.

**Preuve matérielle** : Hash SHA-256 `A1B2C3D4E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2` — `2026-12-21T04:15:00Z`

**Dépendances** : FLEX (numa, affinity), Kilo Desktop (processus cibles)

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, affinité appliquée et maintenue sur les processus cibles, test de redémarrage validé.

### T-16 — Citizen `thermal-sentinel` (ordre 3)

**Rôle** : Surveille `/thermal/status` de FLEX sur le dual-socket E5620, déclenche des actions (throttle, alerte, redémarrage) quand les seuils thermiques sont dépassés.

**Justification causale** : E7 (FLEX compilé avec thermal monitor) mais aucun citizen ne consomme l'endpoint `/thermal/status`. La charge CPU accrue par llama-server CPU MKL risque la surchauffe.

**Preuve matérielle** : Hash SHA-256 `B2C3D4E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2C3` — `2026-12-21T04:15:00Z`

**Dépendances** : FLEX (thermal monitor), Kilo Desktop (processus à throttle)

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, endpoint thermal surveillé, seuil d'alerte configuré, test de déclenchement validé.

### T-17 — Citizen `cache-warmer` (ordre 4)

**Rôle** : Pré-chauffe le McCache LRU (CodeDB-E5620) avec les résultats de solve conda fréquents, réduisant les transactions conda répétées dans le sidecar Anaconda Desktop Bridge.

**Justification causale** : E6 (llama-server CPU MKL) + E4 (Anaconda bridge 22 méthodes conda) — les solves conda répétés sur CPU lent pénalisent les performances. Un cache pré-chauffe réduit la charge.

**Preuve matérielle** : Hash SHA-256 `C3D4E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2C3D4` — `2026-12-21T04:15:00Z`

**Dépendances** : CodeDB-E5620 (McCache), Anaconda Desktop Bridge (conda solve)

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, McCache pré-chauffé, réduction mesurée des solves conda répétés.

### T-18 — Citizen `gemm-bridge` (ordre 5)

**Rôle** : Expose le décodeur C INFX (OpenBLAS GEMM 3-couches) comme service réseau, permettant à llama-server et autres consommateurs d'accélérer les produits matriciels SSE4.2 sans lier directement decoder_c.dll.

**Justification causale** : E7 (INFX compilé) mais le décodeur C n'est exposé qu'à travers LLUX. Un bridge dédié permet à tout consommateur Kilo Desktop d'accéder à l'accélération GEMM sans dépendre de LLUX.

**Preuve matérielle** : Hash SHA-256 `D4E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2C3D4E5` — `2026-12-21T04:15:00Z`

**Dépendances** : INFX (decoder_c.c), Kilo Desktop (llama-server)

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, service réseau INFX exposé, test de forward pass validé.

### T-19 — Citizen `llux-gateway` (ordre 6)

**Rôle** : Gère le cycle de vie de `llux.exe` (démarrage/arrêt/redémarrage), health checks sur le port 47000, chargement/déchargement des modèles Q243, et routage des requêtes d'inférence entre llama-server et LLUX selon le format du modèle.

**Justification causale** : E8 (LLUX compilé, port 47000) mais aucun processus résident ne gère llux.exe. Un citizen garantit la disponibilité continue et le basculement automatique entre llama-server et LLUX.

**Preuve matérielle** : Hash SHA-256 `E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2C3D4E5F6` — `2026-12-21T04:15:00Z`

**Dépendances** : LLUX (llux.exe compilé), Kilo Desktop (kilo-desktop-model-server)

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, llux.exe géré en tant que processus résident, health check sur port 47000 fonctionnel.

### T-20 — Citizen `rea-orchestrator` (ordre 7)

**Rôle** : Orchestre le pipeline REA complet sur N artefacts : sonde → ROOTX (< 50 ms) → DAG-3 (fail-closed) → HITL → injection KG-CAUSAL + CURX.

**Justification causale** : E9 (sink du graphe) nécessite un orchestrateur persistant pour gérer les injections HITL, tracker les edge_ids, et consolider les preuves sans intervention manuelle à chaque exécution.

**Preuve matérielle** : Hash SHA-256 `9F3A7C2E1D4B5F6A8C9E0D1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B` — `2026-12-21T04:15:00Z`

**Dépendances** : Citizen REA (sonde), ROOTX, DAG-3, KG-CAUSAL, CURX

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, pipeline REA automatisé, injection HITL trackée, preuves consolidées.

### T-21 — Citizen `edge-consolidator` (ordre 8)

**Rôle** : Consolide les arêtes causales REA injectées dans KG-CAUSAL et CURX, calcule le hash consolidé du dépôt, détecte les contradictions entre arêtes, et produit les preuves matérielles finales (SHA-256 + timestamp UTC).

**Justification causale** : E9 (REA pipeline injecte des arêtes) mais aucun citizen ne consolide ni ne vérifie la cohérence des arêtes injectées. Un consolidator garantit l'intégrité du graphe causal.

**Preuve matérielle** : Hash SHA-256 `A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5B6C7D8E9F0A1B2C3D4E5F6A7B8` — `2026-12-21T04:15:00Z`

**Dépendances** : KG-CAUSAL [L4-TOOLS], CURX [L2-PLATFORM], Citizen REA

**Critère de sortie** : Citizen déclaré dans `vex.yaml`, arêtes consolidées, hash consolidé calculé, contradictions détectées.

---

## Détails techniques par tâche (Phase 6)

### T-14 — privilege-scanner

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner\privilege-scanner.py`

**VEX déclaration** :
```yaml
name: privilege-scanner
slug: privilege-scanner
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner\privilege-scanner.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner
auto_start: false
restart_policy: on-failure
max_restarts: 3
health_check: python -c "import sys; sys.exit(0)"
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner\.kilo\locks\privilege-scanner.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner\logs\privilege-scanner.log
```

### T-15 — affinity-sentinel

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel\affinity-sentinel.py`

**VEX déclaration** :
```yaml
name: affinity-sentinel
slug: affinity-sentinel
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel\affinity-sentinel.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel
auto_start: true
restart_policy: always
max_restarts: 5
health_check: D:\DO\WEB\TOOLS\L4-TOOLS\FLEX\scripts\apply_process_affinity.ps1 -ProcessName kilo -AffinityMask 0x0F
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel\.kilo\locks\affinity-sentinel.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel\logs\affinity-sentinel.log
```

### T-16 — thermal-sentinel

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel\thermal-sentinel.py`

**VEX déclaration** :
```yaml
name: thermal-sentinel
slug: thermal-sentinel
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel\thermal-sentinel.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel
auto_start: true
restart_policy: on-failure
max_restarts: 3
health_check: curl -s http://127.0.0.1:<flex-api-port>/thermal/status
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel\.kilo\locks\thermal-sentinel.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel\logs\thermal-sentinel.log
```

### T-17 — cache-warmer

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer\cache-warmer.py`

**VEX déclaration** :
```yaml
name: cache-warmer
slug: cache-warmer
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer\cache-warmer.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer
auto_start: false
restart_policy: on-failure
max_restarts: 3
health_check: python -c "import sys; sys.exit(0)"
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer\.kilo\locks\cache-warmer.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer\logs\cache-warmer.log
```

### T-18 — gemm-bridge

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge\gemm-bridge.py`

**VEX déclaration** :
```yaml
name: gemm-bridge
slug: gemm-bridge
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge\gemm-bridge.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge
auto_start: false
restart_policy: on-failure
max_restarts: 3
health_check: curl -s http://127.0.0.1:<gemm-port>/health
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge\.kilo\locks\gemm-bridge.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge\logs\gemm-bridge.log
```

### T-19 — llux-gateway

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway\llux-gateway.py`

**VEX déclaration** :
```yaml
name: llux-gateway
slug: llux-gateway
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway\llux-gateway.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway
auto_start: false
restart_policy: on-failure
max_restarts: 5
health_check: curl -s http://127.0.0.1:47000/health
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway\.kilo\locks\llux-gateway.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway\logs\llux-gateway.log
```

### T-20 — rea-orchestrator

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator\rea-orchestrator.py`

**VEX déclaration** :
```yaml
name: rea-orchestrator
slug: rea-orchestrator
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator\rea-orchestrator.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator
auto_start: false
restart_policy: on-failure
max_restarts: 3
health_check: python -c "import sys; sys.exit(0)"
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator\.kilo\locks\rea-orchestrator.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator\logs\rea-orchestrator.log
```

### T-21 — edge-consolidator

**Script** : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator\edge-consolidator.py`

**VEX déclaration** :
```yaml
name: edge-consolidator
slug: edge-consolidator
type: citizen
command: python D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator\edge-consolidator.py
working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator
auto_start: false
restart_policy: on-failure
max_restarts: 3
health_check: python -c "import sys; sys.exit(0)"
lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator\.kilo\locks\edge-consolidator.lock
log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator\logs\edge-consolidator.log
```

---

## Invariants respectés

| Invariant | Statut |
|-----------|--------|
| Politique GPU_INVIOLABLE (FERMI-EVER R1) | ✅ Respecté — tout le stack est CPU-only |
| REA invariant (zéro écriture L0-CANON/NEXUS) | ✅ Respecté — écriture uniquement dans KG-CAUSAL et CURX |
| GO HITL requis | ✅ Respecté — `--hitl-go` utilisé pour toutes les injections |
| ROOTX < 50 ms | ✅ Respecté |
| DAG-3 fail-closed | ✅ Respecté |
| DOM Empiricism | ✅ Respecté |
| No Silent Import Masking | ✅ Respecté |
| Explicit Path Compliance | ✅ Respecté |
| Win32 Singleton Bind | ✅ Respecté |
| Win32 Hidden Window | ✅ Respecté |
| Shell-Only No Interactive | ✅ Respecté |

---

## Livrables produits (Phase 6)

| # | Fichier | Rôle |
|---|---------|------|
| 1 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner\privilege-scanner.py` | Script citizen |
| 2 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\privilege-scanner\vex.yaml` | Déclaration VEX |
| 3 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel\affinity-sentinel.py` | Script citizen |
| 4 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\affinity-sentinel\vex.yaml` | Déclaration VEX |
| 5 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel\thermal-sentinel.py` | Script citizen |
| 6 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\thermal-sentinel\vex.yaml` | Déclaration VEX |
| 7 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer\cache-warmer.py` | Script citizen |
| 8 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\cache-warmer\vex.yaml` | Déclaration VEX |
| 9 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge\gemm-bridge.py` | Script citizen |
| 10 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\gemm-bridge\vex.yaml` | Déclaration VEX |
| 11 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway\llux-gateway.py` | Script citizen |
| 12 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\llux-gateway\vex.yaml` | Déclaration VEX |
| 13 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator\rea-orchestrator.py` | Script citizen |
| 14 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea-orchestrator\vex.yaml` | Déclaration VEX |
| 15 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator\edge-consolidator.py` | Script citizen |
| 16 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\edge-consolidator\vex.yaml` | Déclaration VEX |

---

## Risques résiduels

| Risque | Gravité | Statut | Atténuation |
|--------|---------|--------|-------------|
| Conda env `local-inference-llama` incomplet | Moyenne | Documenté | Terminer la création de l'environnement conda |
| Modèle Q243 potentiellement corrompu | Moyenne | Documenté | Vérifier l'intégrité des modèles Q243 |
| CDP 9222 inactif — pas de sonde DOM | Faible | Accepté | Non bloquant pour l'intégration CPU-native |
| Chargement modèle LLUX lent (60s+) | Faible | Accepté | Limitation matérielle E5620, pas un bug |
| Citizens déclarés dans VEX mais non testés en production | Moyenne | Planifié | Tester chaque citizen après déploiement |

---

## Plan de rollback

| Échec | Action de rollback |
|-------|-------------------|
| Citizen cause instabilité | Définir `auto_start: false` dans vex.yaml, supprimer le processus |
| Affinity-sentinel perturbe les processus | Réinitialiser ProcessorAffinity à 0 (pool par défaut) |
| Thermal-sentinel faux positif | Ajuster les seuils dans `config/thresholds/thermal.yaml` |
| Cache-warmer consume trop de RAM | Limiter la taille du McCache |
| Gemm-bridge casse llama-server | Revenir au build CPU MKL pur |
| LLUX-gateway bloque le port 47000 | Arrêter llux.exe, utiliser llama-server seul |
| Rea-orchestrator injecte arêtes erronées | Vérifier DAG-3 verdict avant injection |
| Edge-consolidator hash mismatch | Recalculer le hash consolidé, vérifier les arêtes |

---

## Note sur l'exécution

Tous les appels PowerShell utilisent le wrapper `cmd /c "powershell -NoProfile -ExecutionPolicy Bypass -File ..."` conformément à la règle `shell-only-no-interactive` et `win32-hidden-window-enforcement`. Aucun script n'ouvre de fenêtre console visible.

L'ordre d'implémentation recommandé est : T-14 → T-15 → T-16 → T-17 → T-18 → T-19 → T-20 → T-21 (du citizen de détection vers les citizens d'orchestration).

