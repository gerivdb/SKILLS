---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CHAT_PLAYGROUND_NAVIGATION_MAPPING_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/chat-playground-navigation-mapping/SKILL.md
---

# Skill - chat-playground-navigation-mapping

## Objectif

Documenter le **mapping des primitives de navigation** entre les interfaces de chat playground (Gemini, DeepSeek, Qwen) et fournir les procédures de travail (workflows) pour explorer, inspecter et extraire le contenu de chaque conversation.

Ce skill transforme l'exploration empirique DOM/CDP en une procédure reproductible, applicable à n'importe quel chat web.

## Déclencheur

Toute mention de : 'mapping chat playground', 'primitives navigation chat', 'explorer interface chat', 'workflow extraction chat', 'gemini deepseek qwen navigation', 'chat playground cartographie'.

## Table de mapping des primitives

| Primitive | Gemini (gemini.google.com/app) | DeepSeek (chat.deepseek.com) | Qwen (chat.qwen.ai) | Sélecteur générique |
|-----------|-------------------------------|------------------------------|---------------------|---------------------|
| Zone de saisie | `div[aria-label="Saisissez un prompt pour Gemini"]`, `rich-textarea div[contenteditable="true"]` | `div[contenteditable="true"]` | `textarea.message-input-textarea` | `div[contenteditable="true"], textarea, input[type="text"]` |
| Bouton envoyer | `button[aria-label="Envoyer un message"]` | `button[aria-label*="Envoyer"]` | À identifier (non trouvé) | `button[aria-label*="Envoyer"], button[aria-label*="Send"], button[type="submit"]` |
| Nouvelle conversation | `button[aria-label*="Nouvelle"]`, `div.sidebar-entry` | À identifier | `div.sidebar-entry-fixed-list-content`, `a.chat-item-drag-link` | `button, a[role="button"]` contenant "nouvelle conversation" / "new chat" |
| Conteneur réponse | `model-response`, `.markdown-main-panel` | À identifier | À identifier | `model-response, [class*="message"], [class*="response"], [class*="markdown"]` |
| Sélecteur de modèle | À identifier | À identifier | `.model-selector-blank-space` | `[class*="model"], [aria-label*="model"]` |
| Sidebar / historique | `section.gem-banner-container` (pas de sidebar historique) | À identifier | `nav, aside, [class*="sidebar"]` (21 éléments) | `nav, aside, [class*="sidebar"], [class*="history"]` |
| Liens de conversation | À identifier | À identifier | `a[href*="/c/"], a[href*="/chat/"], [class*="conversation-item"]` | `a[href*="/c/"], a[href*="/chat/"], [class*="conversation-item"]` |
| Bannière d'autorisation | `section.gem-banner-container` | À identifier | À identifier | `section.gem-banner-container, [role="dialog"]` |
| Colonne principale | `main` | `main` | `main.main-content` | `main` |

## Workflow d'exploration d'un chat playground

### Étape 0 : Découverte CDP
```
1. Lister les tabs CDP : http://127.0.0.1:9222/json/list
2. Identifier le tab par URL (gemini.google.com/app, chat.deepseek.com, chat.qwen.ai)
3. Se connecter au WebSocket CDP : ws://127.0.0.1:9222/devtools/page/<id>
4. Vérifier document.readyState === 'complete'
```

### Étape 1 : Cartographie du DOM
```
1. Identifier la zone de saisie (textarea, div[contenteditable])
2. Identifier le bouton envoyer (button[aria-label*="Envoyer/Send"])
3. Identifier la sidebar et les liens de conversation
4. Identifier le sélecteur de modèle
5. Identifier le conteneur de réponse (model-response, [class*="message"])
```

### Étape 2 : Navigation inter-conversations
```
1. Cliquer sur un lien de conversation dans la sidebar pour le charger
2. Attendre le chargement du contenu (poll le DOM)
3. Extraire le texte du conteneur de réponse
4. Répéter pour chaque conversation cible
```

### Étape 3 : Extraction de preuve brute
```
1. Timestamp UTC
2. Hash SHA-256 du texte extrait
3. Longueur du texte
4. URL de l'onglet vérifiée
```

## Règles obligatoires

- **Profil 2 obligatoire** : Chromium Profil 2 authentifié (Google Auth ou GitHub Auth selon le service)
- **Zéro script inline** : tout passe par ce skill canonique
- **Un onglet par shard** : ne pas fermer d'onglet tiers
- **Vérifier l'URL avant attache** : confirmation du domaine cible
- **Empirisme DOM** : ne jamais supposer un sélecteur sans preuve CDP préalable
- **Test non déterministe** : ne pas relancer un test échoué sans changer de variable (voir ADR-2026-11-24-002)

## Workflow de changement de conversation (Qwen colonne G)

```
1. Identifier les liens de conversation dans la sidebar gauche
2. Cliquer sur le titre de conversation cible
3. Attendre le chargement (poll le DOM, attendre que len > 300)
4. Vérifier que le conteneur de réponse est rempli
5. Extraire le texte brut
6. Revenir à la liste si nécessaire (bouton retour ou clic sur un autre titre)
```

## Preuve de sortie

```
=== PREUVE CHAT PLAYGROUND ===
Timestamp UTC : <ISO-8601>
URL           : <https://chat.xxx.com/...>
SHA-256       : <hash du texte extrait>
Longueur      : <N> caractères
Chat          : <gemini|deepseek|qwen>
Conversation  : <titre de la conversation>
Sélecteurs utilisés : <liste des sélecteurs validés>
```

## Références

- Skill cdp-gemini-read : lecture DOM Gemini
- Skill cdp-deepseek-navigation : navigation DeepSeek
- Skill cdp-qwen-navigation : navigation Qwen
- ADR-2026-11-24-002 : interdiction répétition test non déterministe
- Règle territoire : chromium-profile2-territory-respect.md

## IntentHash

`0xSKILL_CHAT_PLAYGROUND_NAVIGATION_MAPPING_20261124`

## Version

1.0.0
