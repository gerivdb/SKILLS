---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xNATIVE_TOOL_DISCIPLINE_20261215
name: native-tool-discipline
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Discipline outillage natif vs bash (SLM Fragmented Approach) — priorité aux outils natifs Kilo, bash réservé aux commandes atomiques.
trigger: "toute opération fichier, lecture, écriture, édition, recherche"
---

# Skill native-tool-discipline

## Objet
Éviter le dépassement de capacité du SLM (24 Go RAM, CPU E5620 sans AVX2) en privilégiant les outils natifs Kilo et en limitant bash aux commandes atomiques.

## Règles obligatoires
- Priorité aux outils natifs Kilo : `read`, `write`, `edit`, `glob`, `grep`
- Bash réservé aux commandes courtes (< 3 lignes) ou appels PowerShell isolés via `cmd /c`
- Pas de regex Unicode complexes
- Pas de `task` agents pour recherches multi-fichiers ou multi-repos
- 1 opération = 1 outil = 1 résultat vérifiable

## Checklist
`native-tool-checklist.md`

## Référence ADR
- Règle : SLM Fragmented Approach
- Règle : SLM Hardware Environment
- Référence ADR : ADR-PRIM-001-MASSIVE-DECOMPOSITION
