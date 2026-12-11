---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_QWEN_UI_WIREFRAME_MAPPING_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-qwen-ui-wireframe-mapping/SKILL.md
---

# Skill - cdp-qwen-ui-wireframe-mapping

## Objectif

Documenter le **wireframe UI de l'interface de chat Qwen** (chat.qwen.ai) avec les sélecteurs DOM, les comportements observés et les primitives de navigation pour l'automatisation et l'extraction de données.

Ce skill constitue la cartographie de référence pour interagir avec Qwen via CDP (profil 2, port 9222), en complément des skills `cdp-chat-inject`, `cdp-chat-send` et `cdp-chat-read`.

## Déclencheur

Toute mention de : 'cdp-qwen-ui-wireframe-mapping', 'wireframe Qwen', 'mapping UI Qwen chat', 'sélecteurs DOM Qwen', 'structure interface Qwen', 'chat.qwen.ai wireframe'.

## Structure de l'interface Qwen (résultats observés)

### 1. Structure principale

| Zone | Sélecteur DOM | Rôle |
|------|--------------|------|
| Sidebar gauche | `.chat-left-panel` | Panneau de navigation historique et gestion des sessions |
| Zone centrale | `.chat-messages` / `#chat-message-container` | Conteneur principal de rendu des messages |
| Zone de saisie (bas) | `.chat-layout-input-container` | Bloc composite : textarea, outils, sélecteur de modèle, bouton d'envoi |

### 2. Sélecteurs DOM et comportements

| Élément | Sélecteur | Comportement observé |
|---------|-----------|----------------------|
| Zone de saisie | `#chat-input` ou `.message-input-textarea` | Textarea auto-extensible, capture le focus au chargement |
| Bouton envoyer | `#send-message-button` ou `div.chat-prompt-send-button button` | Devient `disabled` pendant la génération |
| Sélecteur de modèle | `.mode-select` ou `.qwen-thinking-selector` | Dropdown, changement d'état local, mise à jour en-tête |
| Liste conversations | `.chat-left` ou `[data-conversation-id]` | Liste scrollable, clic = navigation SPA |
| Messages réponse | `.response-message-content` ou `.custom-qwen-markdown` | Mise à jour temps réel (streaming) HTML/Markdown |
| Messages utilisateur | `.chat-user-message` ou `.chat-user-message-container-wrapper` | Aligné droite, fond bleu `#2563eb8a`, rendu statique |

### 3. Navigation inter-conversations (colonne gauche)

- **Comportement** : Clic sur une carte de conversation → navigation SPA vers `https://chat.qwen.ai/c/<uuid_conversation>`
- **Mécanisme** : Intercepte l'événement, annule le rechargement natif, exécute `GET /api/v1/chats/<uuid>` pour injecter l'historique sans perte de contexte

### 4. Système de sélection de modèle

- **Présentation** : Menu déroulant (dropdown picker) en haut de la fenêtre ou au-dessus de la zone de saisie
- **Options** : Bascule entre versions (Qwen3-Plus, Qwen3-Max) et modes de raisonnement hybrides ("Auto", "Thinking", "Fast")

### 5. Éléments de branding et identité

- **Logo/Nom** : "Qwen" ou "Qwen Studio" dans l'en-tête de la sidebar et comme favicon
- **Version du modèle** : Nom affiché dans le sélecteur ou l'en-tête (ex: Qwen3-235B, Qwen3.5)

### 6. Gestion de l'état de génération

| Aspect | Détails |
|--------|---------|
| Indicateur visuel | Spinner `.spinner` ou badge `.thinking` à côté du dernier message |
| Bouton envoyer | Passe à `disabled` pendant la génération (`buttonDisableSelector`) |
| Rendu réponse | Streamé token par token dans `.response-message-content` |
| Chaîne de pensée | Exclue automatiquement du rendu final si configuré ("Thinking chain excluded") |

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Qwen (port 9222)
- `QUESTION` : Question à poser à Qwen sur son propre wireframe ou sur un autre sujet
- Bibliothèques : `websockets`, `json`, `asyncio`

## Procédure d'exécution (workflow 3 étapes)

1. **Injecter** : `cdp-chat-inject` avec le prompt dans `textarea.message-input-textarea`
2. **Envoyer** : `cdp-chat-send` avec `button[aria-label*="Envoyer"]` (sélecteur statique)
3. **Lire** : `cdp-chat-read` avec `div.qwen-chat-message.qwen-chat-message-assistant` (dernier message assistant)

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du texte de réponse
- Longueur du texte
- URL de l'onglet Qwen vérifiée
- Statut : `ok` / `no_response`

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié (Google Auth ou GitHub Auth pour Qwen)
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP
- **Surface privée** : Qwen nécessite authentification

## Preuve brute (exemple d'exécution)

```
Timestamp UTC : 2026-11-24T04:20:26Z
URL           : https://chat.qwen.ai/c/12d7f183-5631-4358-a409-9fa50c5f2807
Chat type     : qwen
Longueur      : 4355 caractères
Hash SHA-256  : bd7bb7049a0ca880d4f996d323c23fca951d59f9c5c262f35182e71cb1b2fc2c
Stabilité     : 2 polls consécutifs
Statut        : ok
```

## M3-TREE-ADR

Référence : `cdp-qwen-ui-wireframe-mapping/ADR/M3-TREE-ADR.md`

## Liens GitHub QwenLM (organisation officielle)

| Dépôt | Rôle par rapport à chat.qwen.ai |
|-------|---------------------------------|
| `QwenLM/Qwen-Agent` | Backend de Qwen Chat (« Now Qwen-Agent plays as the backend of Qwen Chat ») |
| `QwenLM/qwen-code` | Client CLI/IDE, authentification compte Qwen, abonnements Plus/Pro |
| `QwenLM/qwen-code-docs` | Documentation associée à qwen-code (incluant chat.qwen.ai pour abonnements) |
| `QwenLM/Qwen3` | Famille Qwen3, Issues et Discussions sur chat.qwen.ai (fonctionnalités, outils web) |
| `QwenLM/Qwen` | Dépôt historique Qwen-Chat (plus activement maintenu) |

**Note** : Aucun dépôt `QwenLM` n'expose le code source complet de `chat.qwen.ai`. L'architecture frontend est couplée à l'infrastructure Alibaba Cloud et n'est pas publiée en auto-hébergement officiel. Liste complète des 62 dépôts : `https://github.com/orgs/QwenLM/repositories`.

## Références

- Skill lié : `cdp-chat-inject`, `cdp-chat-send`, `cdp-chat-read`
- Règle territoire : `chromium-profile2-territory-respect.md`
- Règle DOM empiricism : `rule-dom-empiricism.md`
- Règle non-déterminisme : `ADR-2026-11-24-002`

## IntentHash

`0xSKILL_CDP_QWEN_UI_WIREFRAME_MAPPING_20261124`

## Version

1.0.0
