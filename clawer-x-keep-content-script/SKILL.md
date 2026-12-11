---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CLAWX_KEEP_CONTENT_SCRIPT_20261201
status: active
name: clawer-x-keep-content-script
description: "Content script CLAW-X MV3 pour Google Keep (keep.google.com). Claws : inject_keep, extract_keep, info_keep, claw_status_keep. Sélecteurs Keep-specific, corridor #clawx-keep-kilo1."
location: "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\content_keep.js"
corridor_target: "bae6bd6aab4e9ecf#clawx-keep-kilo1"
corridor_logic: "bae6bd6aab4e9ecf"
instance_version: "Kilo_v1.0.1.1"
worktree: "feat/clawx-dombridge-integration"
targets: ["keep"]
claws: ["inject_keep", "extract_keep", "info_keep", "claw_status_keep"]
untracked: false
---

# SKILL — CLAW-X Content Script pour Google Keep

## Objectif

Content script MV3 pour l'extension CLAW-X sur Google Keep (keep.google.com). Fournit les claws `inject_keep`, `extract_keep`, `info_keep`, `claw_status_keep` pour l'interopérabilité avec Sidekeep-X et KEEP-X Core.

## Fichier

| Fichier | Cible | Sélecteur composeur | Sélecteur d'envoi |
|---------|-------|---------------------|-------------------|
| `content_keep.js` | `https://keep.google.com/*` | `textarea[aria-label*="Note" i]`, `[contenteditable="true"][role="textbox"]`, `.note-editor [contenteditable="true"]` | `button[aria-label*="Créer" i]`, `button[aria-label*="Create" i]`, `button[type="submit"]` |

## Sélecteurs Keep (empiriques)

### Composeur (injection)
- `textarea[aria-label*="Note" i]` — Zone de saisie principale
- `textarea[placeholder*="Note" i]` — Placeholder
- `[contenteditable="true"][role="textbox"]` — Éditeur riche
- `[contenteditable="true"][aria-label*="Note" i]` — Accessible label
- `.note-editor [contenteditable="true"]` — Conteneur éditeur
- `div[contenteditable="true"].note-body` — Corps de note
- `textarea.iz` — Classe observed
- `textarea[jsname]` — Attribut jsname

### Envoi (submit)
- `button[aria-label*="Créer" i]` — Bouton créer (FR)
- `button[aria-label*="Create" i]` — Bouton créer (EN)
- `button[aria-label*="Enregistrer" i]` — Bouton enregistrer (FR)
- `button[aria-label*="Save" i]` — Bouton save (EN)
- `button[type="submit"]` — Submit générique
- `button[data-tooltip*="Créer" i]` — Tooltip créer
- `button[data-tooltip*="Create" i]` — Tooltip create
- `.note-editor button[aria-label*="Done" i]` — Done dans éditeur
- `button.quantumWizButtonPaperbuttonFlat[aria-label*="Créer" i]` — Material button

### Notes (extraction)
- `[class*="note-content"]` — Contenu note
- `[class*="note-text"]` — Texte note
- `[class*="editable-content"]` — Contenu éditable
- `.note-content` — Classe note-content
- `.editable-content` — Classe editable-content
- `[data-note-content="true"]` — Attribut data
- `.IZ6rdc` — Classe observed
- `.h1U9Be` — Classe observed

### Notes archivées
- `[class*="archived-note"]` — Note archivée
- `.archived .note-content` — Contenu dans section archivée

## Méthodes d'injection

- **Textarea/Input** : `textarea.value = text`, dispatch `input` et `change` events + `InputEvent` pour React
- **ContentEditable** : `document.execCommand('insertText', false, text)` ou `textContent = text`, dispatch `input` event
- **Envoi** : Clic sur le bouton Send, ou simulation `KeyboardEvent` (Enter keydown/keypress/keyup)

## Méthodes d'extraction

- Sélecteurs notes : voir ci-dessus
- Déduplication par texte normalisé (`normalizeText`)
- Support notes archivées (flag `archived: true`)
- Retour des `N` dernières notes

## Corridor d'isolation

- **Corridor** : `#clawx-keep-kilo1`
- **Logique partagée** : `bae6bd6aab4e9ecf` (identique aux autres corridors CLAW-X)
- **Garde-fou** : `verify_tab_url_fragment()` dans `cdp_gateway_kilo.py` vérifie la présence du fragment avant connexion CDP

## IntentHash

**0xSKILL_CLAWX_KEEP_CONTENT_SCRIPT_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS (versionning 4 décimales, manifest v1.0.1.2)
- **ADR requis** : ADR-XXX-KEEP-CLAWX-HARMONIZATION (architecture transverse)

## Dépendances

- Extension CLAW-X manifest v1.0.1.2+ (host_permission keep.google.com, content_script content_keep.js)
- Background CLAW-X inchangé (IndexedDB `clawx_memory` compatible)
- Corridor `#clawx-keep-kilo1` déclaré dans `cdp_gateway_kilo.py`