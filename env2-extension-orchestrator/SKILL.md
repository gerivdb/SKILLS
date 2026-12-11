---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_ENV2_EXT_ORCH_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/env2-extension-orchestrator/SKILL.md
---

# Skill - env2-extension-orchestrator

## Objectif

Orchestre le déploiement, la validation et le rechargement des extensions Chromium M3 sur ENV2 via le port CDP 9222 (Profil 2). Fait le pont entre le raisonnement agent et l'exécution matérielle du navigateur.

## Règle d'Or (Obligatoire)

**Interdiction formelle de demander à l'HITL de recharger une extension sans avoir d'abord tenté une injection CDP ou une validation de manifest locale.**

Avant toute sollicitation HITL pour un rechargement d'extension, l'agent DOIT :
1. Valider le `manifest.json` avec `validate_manifest.py`.
2. Tenter une injection CDP via `cdp_reloader.py` sur `ws://127.0.0.1:9222`.
3. N'escalader vers l'HITL qu'en cas d'échec avéré des deux étapes ci-dessus, avec les preuves d'erreur brutes.

## Déclencheurs

- Nouvelle extension M3 à déployer (DEEP-X, GEM-X, QWX, Sidekeep-X).
- Modification d'un `manifest.json` V3.
- Échec de chargement d'une extension dans Chromium Profil 2.
- Demande de rechargement forcé d'un service worker d'extension.

## Entrées

- Chemin vers le dossier de l'extension (contenant `manifest.json`, `content.js`, etc.).
- Port CDP (par défaut `127.0.0.1:9222`).
- Nom du provider (deepseek, gemini, qwen, keep).

## Sorties

- Rapport de validation MV3 (OK ou erreur JSON détaillée).
- Résultat de l'injection CDP (succès / échec + message brut).
- Statut du rechargement (rechargé / en attente / échec).

## Fichiers du Skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Définition du rôle, permissions et règle d'or |
| `validate_manifest.py` | Validation syntaxique et structurelle du `manifest.json` V3 |
| `cdp_reloader.py` | Connexion WebSocket au port 9222 et injection de rechargement |
| `citizen.yaml` | Enregistrement dans DAX (table `citizens`) |

## Règles Opérationnelles

### 1. Validation MV3 avant tout déploiement

Le `manifest.json` doit contenir obligatoirement :
- `manifest_version` = 3
- `name` (string non vide)
- `version` (string semver)
- `action` ou `browser_action`
- `content_scripts` (tableau non vide)

Si un champ manque, le script retourne une erreur JSON et le déploiement est bloqué.

### 2. Injection CDP (méthode préférée)

Connexion WebSocket à `ws://127.0.0.1:9222` :
1. Récupérer la liste des onglets via `Target.getTargets`.
2. Identifier l'onglet de l'extension ciblée.
3. Injecter `chrome.runtime.reload()` via `Runtime.evaluate`.
4. Confirmer le rechargement par un second `Target.getTargets`.

### 3. Méthode de secours (PowerShell)

Si CDP échoue, utiliser PowerShell pour tuer et relancer le processus Chromium Profil 2 proprement, sans perte de session.

## IntentHash

`0xSKILL_ENV2_EXT_ORCH_20261128`

## Permissions Accordées

- Modification des fichiers `.json` et `.js` dans `D:\DO\WEB\TOOLS\L4-TOOLS\`.
- Lancement de commandes de validation de syntaxe (Python).
- Tentative d'injection CDP sur `ws://127.0.0.1:9222`.
- Escalade vers l'HITL uniquement en dernier recours, avec preuves brutes.
