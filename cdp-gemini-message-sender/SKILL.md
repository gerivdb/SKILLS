---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_GEMINI_MESSAGE_SENDER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-message-sender/SKILL.md
---

# M4 Skill — CDP Gemini Message Sender

## Définition

Envoie un message texte à une conversation Gemini quand le DOM est accessible. Tente successivement :
1. `window.SynapticBridge.sendPrompt` (contrat M3SynapticBridge)
2. `postMessage INJECT_PROMPT`
3. Injection DOM directe dans le composeur
4. Simulation de la touche Entrée

**Contraintes fortes** :
- Une seule passe, pas de boucle de lecture
- Arrêt si échec après 3 tentatives
- Pas de calcul par LLM
- Fragment d'URL lu depuis l'argument, jamais deviné (règle cdp-conversation-isolation)

## Prérequis

- Chromium Profil 2, port CDP 9222 actif
- Onglet Gemini ouvert (ou à ouvrir)

## GESTES (séquence atomique)

### GESTE-1 — Naviguer vers la conversation
Page.navigate vers `https://gemini.google.com/app/<fragment>`

### GESTE-2 — Attendre le chargement
Attente du readyState complete (max 30s)

### GESTE-3 — Vérifier SynapticBridge
Lire `typeof window.SynapticBridge`

### GESTE-4 — Envoyer par postMessage ou SynapticBridge
Tenter l'envoi du message

### GESTE-5 — Fallback : injection DOM directe
Chercher le composeur et injecter le texte

### GESTE-6 — Fallback : simulation Entrée
Envoyer la touche Entrée sur le composeur

### GESTE-7 — Calcul du hash du message envoyé (côté ENV2)
```
message_hash = sha256(texte_du_message.encode("utf-8")).hexdigest()
```

### GESTE-8 — Export du rapport (YAML/JSON)

## Tables produites

### Table 1 — gemini_message_log
| Colonne | Type | Description |
|---------|------|-------------|
| message_id | TEXT | Identifiant du message |
| fragment | TEXT | Fragment d'URL de la conversation |
| methode_utilisee | TEXT | Méthode : synaptic_bridge / postMessage / dom_injection / enter |
| statut | TEXT | Statut : sent / failed |
| message_hash | TEXT | Hash SHA-256 du message envoyé |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `send_gemini_message.py` | Implémentation d'envoi (Python) |
| `gemini_message_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
python send_gemini_message.py --fragment bae6bd6aab4e9ecf --message "Rapport de fin de boucle CDP" --output message_log.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-gemini-message-sender` doit être déclaré dans `vex.yaml`.
