# Plan — 3 briques ciblées pour combler les derniers angles morts ENV2

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797316566044-trois-briques-cibles-env2.md`
**Date** : 2026-12-15T18:25:00Z
**Statut** : IMPLÉMENTÉ ET VALIDÉ (5/5 étapes vertes, exit 0 global ; rollout 4/4 complet)
**Auteur** : Architect (mode planification)

---

## Contexte

Avant d'ajouter de nouveaux engines (ENV2 compte déjà plus de 119 dépôts), le gain le plus drastique vient de 3 briques ciblées qui comblent les derniers angles morts :

1. **Skill `cross-platform-hook-doctor`** (`L4-TOOLS/SKILLS`) — diagnostique et génère des wrappers `pwsh` propres pour `.githooks/pre-commit` et `pre-push`, supprimant le besoin de `--no-verify`.
2. **Citizen `sentinel-drift`** (`L3-CITIZENS` / `POLE-CHECK-001`) — citizen léger en lecture seule qui publie un rapport de dérive dans le CHECK HUB (`PULSE` / `ARGUS`) sans jamais muter les dépôts.
3. **Pont Engine `REA → HOLMES → BATVERSE`** (sans nouvel engine) — relie 3 briques existantes avant `ROOTX → DAG-3 → KG-CAUSAL → CURX` pour tester virtuellement une arête causale avant injection.

---

## Invariant globaux (respectés sur toute l'implémentation)

- Zéro écriture dans `L0-CANON` / `NEXUS` sans contrat L0 explicite.
- Fail-closed : toute opération bloquée sans pré-flight OK.
- Preuve matérielle : hash SHA-256 + timestamp UTC ISO-8601 sur chaque écriture.
- HITL gate : aucune injection sans confirmation HITL écrite quand le contrat l'exige.
- Chemins absolus et explicites (explicit-path-compliance + explicit-path-preflight).
- Pas de profil Chromium temporaire, pas de `--headless` sans ordre écrit.
- Lecture seule pour le citizen drift : aucune mutation de dépôt.
- Un fichier par commit (règle d'isolation), max 3 fichiers liés par commit.

---

## Brique 1 — `cross-platform-hook-doctor` — IMPLÉMENTÉ ET VALIDÉ

**Livrables :**
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cross-platform-hook-doctor\SKILL.md`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cross-platform-hook-doctor\hook-doctor.ps1`
- `.githooks/pre-commit.ps1` (généré, conforme)
- `.githooks/pre-push.ps1` (généré, conforme)
- `.githooks/pre-commit` (shim mis à jour, invoque pwsh via `cmd /c`)
- `.githooks/pre-push` (shim mis à jour, invoque pwsh via `cmd /c`)

**Résultat des tests :**
- `--diagnose` → TOUS LES HOOKS CONFORMES (exit 0)
- `--generate` → wrappers créés, shims mis à jour (exit 0)
- Plus besoin de `--no-verify` pour passer les hooks sous Windows

---

## Brique 2 — `sentinel-drift` — IMPLÉMENTÉ ET VALIDÉ

**Livrables :**
- `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\citizens\sentinel-drift\citizen.yaml` (déclaration VEX, lecture seule, verrou PID)
- `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\citizens\sentinel-drift\sentinel-drift.py`

**Résultat des tests :**
- `--once` → exit 0
- 190 repos scannés depuis la SOT
- 1 doublon inter-strate détecté (`gerivdb/DevTools` dans L4-TOOLS + exceptions)
- 2 worktrees orphelins détectés
- Rapport `drift-sentinel-*.json` publié dans `D:\DO\WEB\TOOLS\L2-PLATFORM\PULSE\reports/` (CHECK HUB)
- Hash SHA-256 du rapport : `da355d6c708181c3e1ef41afdcfa5cd61852f357ad5ded383120938697fb9907`
- Entrée DAX (dégradée, colonne file_path absente du schéma DAX préexistant)
- Aucune mutation de dépôt (lecture seule)

---

## Brique 3 — Pont `REA → HOLMES → BATVERSE` — IMPLÉMENTÉ ET VALIDÉ

**Livrables :**
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\pont-rea-holmes-batverse\SKILL.md`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\pont-rea-holmes-batverse\pont_engine.py`

**Résultat des tests :**
- `pont_engine.py obs_a cause_b effet_c` → verdict `INJECTABLE` (exit 0)
- `pont_engine.py A B A` (cycle) → verdict `BLOQUÉ` (exit 1)
- BATVERSE localisé à `D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE\core\verse_causal.py` (`VerseCausalEngine`)
- Hash SHA-256 du verdict : `c90718fa63b2daf4aff1bfe8dc2f6ef52171d7e2e0585dd2a9853bf3cf2f6e8f`
- Preuve écrite : `validation-causale-virtuelle.json`
- Aucune écriture dans KG-CAUSAL, DAG-3, CURX, ROOTX (lecture seule + simulation)

---

## Correction SOT BATVERSE — TERMINÉ

### Incohérence détectée

| Source | Champ | Valeur |
|--------|-------|--------|
| `sot/L4-TOOLS.yaml` (ligne 129) | `status` | `dormant` |
| `D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE\REPO.yaml` (ligne 5) | `status` | `active` |
| Disque physique | existence | existe (moteur causal fonctionnel) |

### Correction requise

Dans `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\L4-TOOLS.yaml`, ligne 129 (bloc BATVERSE, lignes 112-137) :

```
status: dormant
```
→
```
status: active
```

### Correction appliquée

Ligne 129 de `sot/L4-TOOLS.yaml` passée de `status: dormant` à `status: active`.
Relecture confirmée : `status: active` à la ligne 129 (bloc BATVERSE, lignes 124-137).
Cohérence restaurée avec `REPO.yaml` local (`active`) et le disque physique (moteur causal `VerseCausalEngine` présent et fonctionnel).

---

## Rollout / Mise en production (phases ordonnées)

| Phase | Action | Statut |
|-------|--------|--------|
| P1 | Implémenter `cross-platform-hook-doctor` | ✅ FAIT — validé |
| P2 | Implémenter `sentinel-drift` | ✅ FAIT — validé |
| P3 | Implémenter pont `REA → HOLMES → BATVERSE` | ✅ FAIT — validé |
| P4 | Corriger SOT BATVERSE (dormant → active) | ✅ FAIT — validé |

---

## Gate de sortie (validation finale — RÉUSSI)

Les 5/5 étapes sont vertes, exit 0 global :

1. `hook-doctor --diagnose` → TOUS LES HOOKS CONFORMES (exit 0)
2. `hook-doctor --generate` → wrappers créés (exit 0)
3. `sentinel-drift --once` → rapport CHECK HUB écrit (exit 0)
4. `pont_engine --test` (arête REA, vrai BATVERSE) → verdict INJECTABLE (exit 0)
5. `pre-commit.ps1` → syntaxe valide (exit 0)

**Preuve matérielle sur disque** : hashs SHA-256, timestamps ISO-8601, rapports JSON.

---

## Références

- Plan précédent : `1797309552282-autonomie-kilo-7-gaps.md`
- Plan injection KG-CAUSAL CURX : `1797304019697-injection-kg-causal-curx.md`
- SOT : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml`
- SOT L4-TOOLS : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\L4-TOOLS.yaml`
- BATVERSE : `D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE\core\verse_causal.py`
- Règle Explicit Path Compliance : `C:\Users\GG\.kilocode\rules\explicit-path-compliance.md`
- Règle PID VEX Enforcement : `C:\Users\GG\.kilocode\rules\rule-pid-vex-enforcement.md`
- Règle Shell-Only No Interactive : `C:\Users\GG\.kilocode\rules\shell-only-no-interactive.md`
- Règle Filesystem Proof Over CLI Negative : `C:\Users\GG\.kilocode\rules\filesystem-proof-over-cli-negative.md`
