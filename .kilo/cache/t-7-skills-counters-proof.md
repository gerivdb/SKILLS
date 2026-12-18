# T-7 Preuve — Compteurs SKILLS recalculés (Phase A)

## Source
T-1 mesures.

## Récapitulatif
- SKILL.md disque (1 niveau) : **512**
- REGISTRY.yaml header total_skills : **105** → écart disque−header = 407
- REGISTRY.yaml metadata total_skills : **89** → écart disque−metadata = 423
- REGISTRY.yaml `- id:` entrées : **120** → écart disque−id = 392
- MANIFEST.json skills : **185** → écart disque−MANIFEST = 327

## Source unique proposée
Disque (512) comme source de vérité physique ; registres à resynchroniser vers le disque (écarts à résorber, écritures en attente de GO Geri).

## Statut
T-7 terminée — lecture seule.
