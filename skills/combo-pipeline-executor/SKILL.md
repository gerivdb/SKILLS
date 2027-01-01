---
type: skill
version: "1.0.0"
date: "2026-10-25"
intent_hash: 0xCOMBO_PIPELINE_EXECUTOR_20261025
status: active
---

# Skill: combo-pipeline-executor

## R�le
Moteur d'ex�cution synaptique qui encha�ne une s�rie de skills unitaires avec passage d�terministe de contexte via m�moire partag�e (JSON-RPC/stdin).

## Objectif
Ex�cuter un pipeline de skills en s�quence, o� la sortie JSON-RPC de chaque skill devient l'entr�e d�terministe du suivant, avec isolation de contexte et tra�abilit� WAL � chaque �tape.

## Script
`scripts/execute.ps1` � ex�cute un pipeline de skills en s�quence

## Usage
```powershell
# Ex�cuter un combo depuis un fichier de d�finition
.\scripts\execute.ps1 -ComboFile "${ECOS_ROOT}/L4-TOOLS/SKILLS/combos/combo-incident-triage.json" -Context @{"sessionId"="sess-001"}

# Ex�cuter avec contexte inline
.\scripts\execute.ps1 -Skills @("skill-a","skill-b") -Context @{"userId"="u42"}
```

## Format de d�finition de combo (JSON)
```json
{
  "comboId": "combo-incident-triage",
  "version": "1.0.0",
  "skills": [
    { "id": "skill-a", "input": {} },
    { "id": "skill-b", "input": { "dependsOn": "skill-a" } }
  ],
  "context": { "sessionId": "sess-001" }
}
```

## WAL NEXUS
- Entit� : COMBO_PIPELINE_EXECUTOR
- Action : execute_pipeline
- WAL path : WAL/combo/pipeline-executor.wal
- Preuve : `[COMBO_EXEC] comboId=<id> skill=<id> status=OK|FAIL contextHash=<SHA256> ts=<UTC>`
- Contrat : chaque comp�tence du pipeline �crit son propre enregistrement WAL avant de passer le contexte au suivant.

## Anti-patterns
- Ne jamais ex�cuter deux comp�tences en parall�le sans isolation de contexte
- Ne jamais modifier le contexte interm�diaire entre deux comp�tences du m�me pipeline
- Ne pas omettre l'enregistrement WAL avant le passage de contexte

## R�f�rences
- ADR : PRD-MOC-GEN-012 DESIGN-C (pipelines synaptiques)
- INTENT : INTENT-COMBO-PIPELINE-EXECUTOR (GOVERNANCE-HUB/INTENTS/)