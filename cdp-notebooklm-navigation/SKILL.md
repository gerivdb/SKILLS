---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_NOTEBOOKLM_NAVIGATION_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-notebooklm-navigation/SKILL.md
---

# Skill - cdp-notebooklm-navigation

## Objectif

Reference et documente l'acces a Google NotebookLM (anciennement Project Tailwind) via l'URL canonique `https://notebook.google.com/?pli=1`. Fournit les primitives de navigation, les observations DOM, et les limites d'acces pour interagir avec NotebookLM depuis l'ecosysteme ENV2/ENV3 via Chromium Profil 2 (CDP port 9222).

Ce skill est un point d'acces supplementaire a Gemini (qui invoque NotebookLM via le dialogue d'autorisation "retrieve relevant chunks"). Il permet de contacter NotebookLM directement quand c'est preferable ou plus rapide.

## URL canonique

```
https://notebook.google.com/?pli=1
```

## Declencheur

Toute mention de : 'notebook.google.com', 'acces notebooklm direct', 'naviguer notebooklm', 'consulter carnet notebooklm', 'notebooklm cdp', 'notebooklm dom'.

## Contraintes

- **Attach-only** : se connecter a une cible CDP deja decouverte (`cdp-gemini-discover` ou lancement direct via `launch_profile2.ps1`).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : utilisation exclusive du vrai Profil 2 Chromium avec cookies reels. Aucun profil temporaire/jetable.
- **Pas de CLI ni de GitHub direct sur notebook.google.com** : c'est un service SaaS propriétaire Google. Aucun endpoint CLI, aucun repository GitHub public des internes n'est accessible. L'acces se fait uniquement par le navigateur authentifie via CDP.
- **Respect du territoire Chromium** : un onglet par shard, verification d'URL avant attache, interdiction de fermeture d'onglet tiers.

## Entrees

- `WS_URL` : URL WebSocket CDP de la cible Gemini ou NotebookLM (port 9222)
- `NOTEBOOK_URL` : `https://notebook.google.com/?pli=1` (canonique, a utiliser tel quel)
- Bibliothèques : `websockets`, `json`, `asyncio`

## Observations DOM et primitives de navigation (premier scan)

Ces observations sont issues des sessions CDP sur Gemini/NotebookLM (ENV3) :

1. **Gemini invoque NotebookLM via une bannière d'autorisation** :
   - Texte : `"Let Gemini use \"retrieve relevant chunks\" from Gemini Notebook"`
   - Boutons : `Refuser` (jslog `329110`) / `Autoriser` (jslog `329111`)
   - Conteneur : `section.gem-banner-container.ng-star-inserted` (`div.button-group`, w≈668, h≈36)
   - Le bouton `Autoriser` est identifiable via CDP `Runtime.evaluate` avec sélecteur scoped `section.gem-banner-container` visible.

2. **NotebookLM dans Gemini** :
   - Quand autorise, Gemini peut lire les carnets NotebookLM (sources actives, notes Keep).
   - Sans autorisation, le contenu NotebookLM n'est pas accessible depuis Gemini.

3. **Pas de modal bloquant** : le dialogue Notebook dans Gemini est une bannière (`section.gem-banner-container`), pas un `role=dialog`/`aria-modal`. Le DOM reste lisible en lecture via CDP meme quand la bannière est presente.

## Limites d'acces (verifie)

| Question | Reponse |
|----------|---------|
| CLI direct vers notebook.google.com ? | Non. Service SaaS Google proprietarie, aucun CLI expose. |
| GitHub des internes NotebookLM ? | Non accessible. Code non ouvert publiquement. |
| API REST publique documentée ? | Non documentée publiquement. Les skills GAS existants utilisent `notebooklm.google.com/v1/...` via `UrlFetchApp` (Google Apps Script), non directement depuis l'ecosysteme ENV2. |
| Acces via CDP ? | Oui, via Chromium Profil 2 sur port 9222, authentifie avec cookies reels. |
| Acces sans autorisation Gemini ? | Non. La bannière "retrieve relevant chunks" doit etre autorisee pour que Gemini lise les carnets NotebookLM. |

## Skills lies (ecosysteme)

- `m3-omni-notebook-bridge` : point d'entree GAS pour detecter nouvelles conversations NotebookLM via webhooks, creer nœuds M3-Tree.
- `m3-notebook-workspace-registrar` : ajoute automatiquement conversations NotebookLM au workspace cible (GERICODE_3_TARGET).
- `cdp-gemini-notebook-auth` : clic sur "Autoriser" de la bannière Gemini Notebook via CDP.
- `cdp-gemini-read` : lecture DOM des reponses Gemini (filtre les bannières Notebook).

## Procédure d'acces direct (quand preferable)

1. Lancer/verifier Chromium Profil 2 via `launch_profile2.ps1` (CDP port 9222).
2. Découvrir la cible CDP (`cdp-gemini-discover` ou navigation directe vers `https://notebook.google.com/?pli=1`).
3. Se connecter en WebSocket CDP (`ws://127.0.0.1:9222/devtools/page/<id>`).
4. Injecter/naviguer vers l'URL canonique si l'onglet courant n'est pas NotebookLM.
5. Verifier l'URL de l'onglet avant toute operation CDP (règle territoire Profil 2).
6. Extraire le contenu des carnets via `Runtime.evaluate` sur le DOM NotebookLM.

## Sortie

Preuve brute : timestamp UTC, hash SHA-256 du contenu extrait, longueur, URL verifiée.

## Références

- URL canonique : `https://notebook.google.com/?pli=1`
- Skills lies : `cdp-gemini-notebook-auth`, `m3-omni-notebook-bridge`, `m3-notebook-workspace-registrar`, `cdp-gemini-read`
- Règle territoire : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-profile2-territory-respect.md`
- Règle invariants runtime : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-runtime-invariants.md`

## IntentHash

`0xSKILL_CDP_NOTEBOOKLM_NAVIGATION_20261124`

## Version

1.0.0
