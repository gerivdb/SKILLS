# T-1 Preuve — SKILLS disque (Phase A)

## Contexte
Dépôt SKILLS : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS`
Règles appliquées : lecture seule, pas de création, 1 niveau de sous-dossiers.

## Mesures
- SKILL.md sur disque (1 niveau) : **512** (0 à la racine ; tous dans sous-dossiers immédiats)
- REGISTRY.yaml header `total_skills` : **105** (ligne 5)
- REGISTRY.yaml metadata `total_skills` : **89** (ligne 1521 ; valid_skills 88 / invalid_skills 0 ; source physical_scan ; scan_timestamp 2026-10-25T06:55:00Z)
- REGISTRY.yaml `- id:` entrées skills : **120**
- MANIFEST.json `skills` entrées : **185**
- HEAD SKILLS : `fc933b8e718eb13ba2685697fa0b314df43e3ba2`
- Éléments non committés SKILLS : **12**

## Hashes
- REGISTRY.yaml : `D2A4C643B4B4F7E0D717B6506560209B7D406462A897DE89E5FF9607120FD220`
- MANIFEST.json : `0928C8E8A7F9104E60676F32E2EC80D05933C6CA0E18B7D22ADA2576119E7387`

## Écarts nommés (T-1)
1. disque(512) vs header REGISTRY(105) = **407**
2. disque(512) vs metadata REGISTRY(89) = **423**
3. disque(512) vs -id: REGISTRY(120) = **392**
4. disque(512) vs MANIFEST(185) = **327**
5. header REGISTRY(105) vs metadata REGISTRY(89) = **16** (contradiction interne fichier)
6. metadata REGISTRY total_skills(89) vs -id:(120) = **31** (contradiction interne metadata)
7. header REGISTRY(105) vs MANIFEST(185) = **80**
8. -id: REGISTRY(120) vs MANIFEST(185) = **65**

## Statut
T-1 terminée — aucune création, lecture seule, preuves produites.
