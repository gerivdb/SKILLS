---
type: SKILL
name: gericode-v910-callbacks
description: Bus de communication inter-couloirs via callbacks JSON V9.10 dans .kilo/session_callbacks/. Injection, lecture, schéma, multicast, payload binaire, horodatage UTC.
version: 1.0.0
intent_hash: 0xGERICODE_V910_CALLBACKS_20261024
---
# Skill Callbacks V9.10 GeriCode

## Quand utiliser
- Pour faire communiquer deux couloirs isoles (worktrees physiques distincts)
- Pour injecter un artefact JSON lisible par un autre couloir sans modification directe de ses fichiers
- Pour diffuser un meme payload a plusieurs destinataires (multicast)
- Pour transmettre un artefact binaire avec reference dans le callback

## Schema V9.10 canonique
{
  "schema_version": "9.10",
  "execution_mode": "@real | @plan | @simulation",
  "mission_id": "STRING_UNIQUE",
  "from": "couloir-source",
  "to": "couloir-cible | [liste]",
  "status": "sent | completed | failed",
  "auto_dispatched": true | false
  "artifacts": ["chemin/fichier.md"],
  "verified_artifacts": ["chemin/fichier.md"],
  "verifications": { "g_proof": "PASSED | INVALID", "rc": 0 },
  "timestamp": "yyyyMMdd_HHmmss",
  "sent_at": "ISO-UTC",
  "next_hint": "instruction pour le destinataire"
}

## Procedure d'injection
Depuis n'importe quel couloir :
Set-Content -Path .kilo/session_callbacks/mission.json -Value payload -Encoding UTF8

## Lecture par le couloir destinataire
Get-Content <callback>.json -Raw | ConvertFrom-Json

## No-go zones
- Here-string PowerShell inline dans bash (erreur de parseur)
- Modification directe de fichiers dans un autre worktree
- Callback sans schema_version 9.10 (non reconnu par le watcher)

## Methodes faisables
- Ping-pong C2->C3->C2
- Multicast C1->C2+C3 (tableau to)
- Payload binaire avec hash SHA256
- Horodatage strict ISO-UTC
- Detection callback corrompu (g_proof=INVALID)

## Reférences
- references/schema-v910.md : schema detaille et exemples
