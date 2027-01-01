---
type: skill
version: "1.0.0"
date: "2026-10-25"
intent_hash: 0xCOMBO_DEPENDENCY_RESOLVER_20261025
status: active
---

# Skill: combo-dependency-resolver

## R�le
Calcule le graphe de d�pendances (DAG) avant d'ex�cuter un Combo, afin de d�terminer l'ordre d'ex�cution valide et de d�tecter les cycles.

## Objectif
Analyser les d�pendances entre les skills d'un combo, construire le DAG associ�, v�rifier l'absence de cycle, et retourner un ordre d'ex�cution topologiquement tri�.

## Script
`scripts/resolve.ps1` � r�sout les d�pendances d'un combo

## Usage
```powershell
# R�soudre les d�pendances d'un combo depuis un fichier JSON
.\scripts\resolve.ps1 -ComboFile "${ECOS_ROOT}/L4-TOOLS/SKILLS/combos/combo-incident-triage.json"

# Valider un DAG sans ex�cuter
.\scripts\resolve.ps1 -Skills @("skill-a","skill-b","skill-c") -Dependencies @{ "skill-b"="skill-a"; "skill-c"="skill-b" }
```

## Format de d�finition des d�pendances (JSON)
```json
{
  "comboId": "combo-incident-triage",
  "skills": [
    { "id": "skill-a", "dependsOn": [] },
    { "id": "skill-b", "dependsOn": ["skill-a"] },
    { "id": "skill-c", "dependsOn": ["skill-a", "skill-b"] }
  ]
}
```

## WAL NEXUS
- Entit� : COMBO_DEPENDENCY_RESOLVER
- Action : resolve_dag
- WAL path : WAL/combo/dependency-resolver.wal
- Preuve : `[COMBO_DAG] comboId=<id> skills=<N> edges=<N> hasCycle=<true|false> order=<JSON> ts=<UTC>`
- Contrat : aucun cycle n'est tol�r� ; si un cycle est d�tect�, le code de sortie est 3 et l'ex�cution est bloqu�e.

## Algorithme
1. Lecture de la liste des skills et de leurs d�pendances
2. Construction de la matrice d'adjacence
3. D�tection de cycle (DFS avec marquage blanc/gris/noir)
4. Tri topologique (Kahn's algorithm)
5. Retour de l'ordre d'ex�cution et du graphe

## Anti-patterns
- D�pendance circulaire entre deux skills (cycle de longueur 2)
- D�pendance transitive implicite non d�clar�e
- Skill r�f�renc� mais absent de la liste des skills du combo

## R�f�rences
- ADR : PRD-MOC-GEN-012 DESIGN-D (graphe de d�pendances DAG)
- INTENT : INTENT-COMBO-DEPENDENCY-RESOLVER (GOVERNANCE-HUB/INTENTS/)