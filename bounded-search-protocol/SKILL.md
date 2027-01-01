---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xBOUNDED_SEARCH_PROTOCOL_20261215
name: bounded-search-protocol
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Protocole de recherche bornée (anti-ratissage) — 1 appel non-récursif par strate, marqueurs exacts uniquement.
trigger: "recherche fichier, recherche contenu, audit strate, détection doublon"
---

# Skill bounded-search-protocol

## Objet
Éviter le ratissage global sur `${ECOS_WEB}/` qui génère des faux positifs et noie le signal. Imposer une recherche bornée, strate par strate.

## Règles obligatoires
- 1 appel non-récursif par strate (`Get-ChildItem -Directory -Name` profondeur 1 sur L0–L6)
- Marqueurs exacts uniquement (namespace unique, pas de sous-chaîne générique)
- Interdiction de `rg` / `grep` récursif global sans chemin cible explicite
- Preuve de borne : lister les dossiers scannés et exclus

## Script
`bounded-search.ps1`

## Référence ADR
- Règle : SLM Fragmented Approach (opérations atomiques)
- Règle : Explicit Path Compliance
- Référence ADR : ADR-PRIM-001-MASSIVE-DECOMPOSITION
