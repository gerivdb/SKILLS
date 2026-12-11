---
name: jevx-deterministic-causal
description: Exécution déterministe causal du décideur JEVX (/v1/systemone) via boot sequence, verrous pré-exécution CDP, et validation croisée ADR. Garantit l'absence de script inline et la réutilisation des Skills/Citizens canoniques.
---
# jevx-deterministic-causal

## Rôle

Skill d'exécution déterministe causal du décideur typé JEVX (port 8082, endpoint `/v1/systemone`). Il impose une séquence de démarrage structurée (Boot Sequence) avec verrous mécaniques empêchant toute action avant validation des Skills L4, Citizens L3 et du Profil CDP Chromium 9222. Interdit toute écriture de script inline Python/PowerShell : seul le Skill existant est invoqué.

## Contraintes (HOTL, REF-216, boot-sequence)

- **Attach-only CDP** : se connecter uniquement à l'instance Chromium déjà exposée sur `127.0.0.1:9222`. Interdit de lancer Chromium/Chrome.
- **Pre-flight obligatoire** : ping `http://127.0.0.1:9222/json/version` avant toute action. Si statut ≠ 200 ou target_id ≠ Profil 2 → blocage immédiat `ERR_CDP_OFFLINE`.
- **Inventaire Skills L4** : lecture forcée du répertoire `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` avant chaque mission. Comparaison binaire avec les Skills requis.
- **État Citizens L3** : vérification de la présence des fichiers de contexte citoyen. Absence = rechargement systématique depuis le dépôt Git local.
- **Pas de script inline** : aucune création de fichier `.py`/`.ps1` jetable. Utiliser uniquement les Skills existants et le Citizen déclaré.
- **Window invisible** : tout lancement via CDP ou processus résident doit utiliser `-WindowStyle Hidden` ou `CREATE_NO_WINDOW`.
- **Validation croisée** : jamais d'utilisation d'une méthode CDP sans citer sa signature ADR (ex: avant `Input.insertText`, citer `ADR-deepseek-synaptic-gateway-cdp §3.1`). Absence de citation → commande rejetée par le HITL.

## Entrées / dépendances

- CDP `http://127.0.0.1:9222/json/version`, `/json/list` (targets page Qwen/Gemini/DeepSeek).
- Tab cible : page chat ouverte sur `https://chat.qwen.ai/c/0c6d9a53-df72-43e0-b252-1c288883e54e` (target ID `73E3FB362CCE3BEB4A82C1ACB8E428C4`).
- JEVX path : `D:\DO\WEB\TOOLS\L4-TOOLS\JEVX`.
- JEVX endpoint : `http://127.0.0.1:8082/health` et `POST /v1/systemone`.
- KIX : `D:\DO\WEB\TOOLS\L1-INFRA\KIVA-CLI` (service discovery, daemon manager).
- Skills L4 déjà déclarés : `deepseek-synaptic-gateway-cdp`, `cdp-chat-gemini-read`, `skills-lifecycle-governance`.
- Citizens L3 déclarés : `jevx-causal-runner` (VEX).
- Registre : `known_repositories.yaml` (GOVERNANCE-HUB).

## Comportement (Boot Sequence déterministe causal)

### ÉTAPE 1 — Verrouillage pré-exécution
1. `GET http://127.0.0.1:9222/json/version` → vérifier statut 200 et navigateur Chromium Profil 2.
2. `GET http://127.0.0.1:9222/json/list` → identifier la cible Qwen (target ID).
3. Lire l'inventaire Skills L4 (`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS`).
4. Vérifier l'état Citizens L3 (`vex.yaml`, fichiers de contexte citoyen).
5. Si une vérification échoue → blocage avec code d'erreur, pas de continuation.

### ÉTAPE 2 — Séquence d'injection systématique (chaque tour)
Injecter via CDP les trois vecteurs :
- `INJECT_SKILLS_L4` : liste des méthodes autorisées (ex: `Input.insertText`, `Runtime.evaluate`).
- `INJECT_CITIZENS_L3` : rappel des contraintes souveraines et patriotiques.
- `INJECT_ADR_ACTIVE` : ADRs pertinents montés comme variables globales en lecture seule.

### ÉTAPE 3 — Validation croisée
Avant toute méthode CDP, citer la signature ADR correspondante. Exemple : avant `Input.insertText`, citer `deepseek-synaptic-gateway-cdp §3.1`.

### ÉTAPE 4 — Exécution JEVX
1. Vérifier `http://127.0.0.1:8082/health` → statut 200.
2. `POST /v1/systemone` avec payload de décision typée (choice / score / noul).
3. Récupérer la réponse brute (stdout, code de retour, hash SHA-256).
4. Écrire la preuve dans le WAL (WAL-0x243).

## Critères de succès

- JEVX répond `/health` avec statut 200.
- `POST /v1/systemone` retourne une décision typée (choice / score / noul) valide.
- Preuve brute produite : hash SHA-256 de la réponse, timestamp UTC, target ID CDP.
- Aucun script inline créé.
- Hash de la réponse recalculé sur le fichier/résultat actuel sur disque (règle Preuve Fraîche).

## Observabilité

- `e2e_output/.heartbeat/jevx_causal` : heartbeat du daemon.
- `f_daemon_frontmatter_evidence.json` : preuve d'exécution du Citizen.
- ledger/WAL 0x243 : entrées append-only des exécutions JEVX.
- `scripts/verify_jevx_causal.py` : preuve d'acquittement avec hash SHA-256 et timestamp UTC.

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\jevx-deterministic-causal\SKILL.md` |
| Citizen VEX | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\jevx-causal-runner\vex.yaml` |
| JEVX daemon | `D:\DO\WEB\TOOLS\L4-TOOLS\JEVX\scripts\jevx_daemon.py` |
| JEVX KIX control | `D:\DO\WEB\TOOLS\L4-TOOLS\JEVX\scripts\jevx_kix_control.py` |

## Hash de ce skill

Horodatage: 2026-11-25T21:30:00Z | WAL: 0x243 | IntentHash: 0xSKILL_JEVX_DETERMINISTIC_CAUSAL_20261125
