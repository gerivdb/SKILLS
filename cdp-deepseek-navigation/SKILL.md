---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_DEEPSEEK_NAVIGATION_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-deepseek-navigation/SKILL.md
---

# Skill - cdp-deepseek-navigation

## Objectif

Reference et documente l'acces a DeepSeek Chat via l'URL canonique `https://chat.deepseek.com/`. Fournit les primitives de navigation, les observations DOM, et les limites d'acces pour interagir avec DeepSeek depuis l'ecosysteme ENV2/ENV3 via Chromium Profil 2 (CDP port 9222).

DeepSeek est l'un des sub-ENV6 privilèges. C'est un chat personnel (surface privée), accessible uniquement en authentifié.

## URL canonique

```
https://chat.deepseek.com/
```

## Declencheur

Toute mention de : 'chat.deepseek.com', 'acces deepseek direct', 'naviguer deepseek', 'consulter deepseek', 'deepseek cdp', 'deepseek dom', 'sub-env6 deepseek'.

## Contraintes

- **Authentification obligatoire** : DeepSeek requiert une authentification (Google Auth ou GitHub Auth selon la config du compte). Sans cookies de session valides, l'acces est refusé. Le Profil 2 Chromium doit être deja authentifie.
- **Attach-only** : se connecter a une cible CDP deja decouverte (`cdp-gemini-discover` ou lancement direct via `launch_profile2.ps1`).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : utilisation exclusive du vrai Profil 2 Chromium avec cookies reels. Aucun profil temporaire/jetable.
- **Surface privée** : c'est un chat personnel, non accessible au grand public sans authentification. Respecter la confidentialite des conversations.
- **Respect du territoire Chromium** : un onglet par shard, verification d'URL avant attache, interdiction de fermeture d'onglet tiers.

## Entrees

- `WS_URL` : URL WebSocket CDP de la cible (port 9222)
- `DEEPSEEK_URL` : `https://chat.deepseek.com/` (canonique, a utiliser tel quel)
- Bibliothèques : `websockets`, `json`, `asyncio`

## Observations attendues (a verifier au premier acces)

1. Page de connexion si non authentifie (redirection vers login).
2. Interface de chat si authentifie (zone de saisie, historique, bouton envoi).
3. Bouton "Envoyer" analogue à Gemini : `button[aria-label*="Envoyer"]` ou equivalent.
4. Conteneurs de réponse : selectors a identifier via CDP `Runtime.evaluate` (pas de supposition DOM).

## Limites d'acces

| Question | Reponse |
|----------|---------|
| CLI direct vers chat.deepseek.com ? | Non. Service SaaS proprietaire, aucun CLI expose. |
| GitHub des internes DeepSeek ? | Non accessible. |
| API REST publique ? | Non documentée publiquement pour l'interface web chat. |
| Acces via CDP ? | Oui, via Chromium Profil 2 sur port 9222, authentifie avec cookies reels. |
| Acces sans authentification ? | Non. Redirection vers page de connexion. |

## Skills lies

- `cdp-notebooklm-navigation` : patron identique pour NotebookLM.
- `cdp-qwen-navigation` : patron identique pour Qwen.
- `cdp-gemini-notebook-auth` : gestion dialogue d'autorisation Gemini Notebook.
- `cdp-gemini-read` : lecture DOM des reponses (filtre bannières).

## Procédure d'acces

1. Lancer/verifier Chromium Profil 2 via `launch_profile2.ps1` (CDP port 9222).
2. Découvrir la cible CDP ou naviguer directement vers `https://chat.deepseek.com/`.
3. Se connecter en WebSocket CDP (`ws://127.0.0.1:9222/devtools/page/<id>`).
4. Verifier l'URL de l'onglet avant toute operation CDP (règle territoire Profil 2).
5. Si page de connexion : s'arreter (requiert authentification manuelle préalable dans Profil 2).
6. Si interface chat : injecter le prompt, cliquer "Envoyer", extraire la reponse via `Runtime.evaluate`.

## Sortie

Preuve brute : timestamp UTC, hash SHA-256 du contenu extrait, longueur, URL verifiée, statut authentification.

## Références

- URL canonique : `https://chat.deepseek.com/`
- Règle territoire : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-profile2-territory-respect.md`
- Règle invariants runtime : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-runtime-invariants.md`

## IntentHash

`0xSKILL_CDP_DEEPSEEK_NAVIGATION_20261124`

## Version

1.0.0
