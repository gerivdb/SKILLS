# T-5 Preuve — VEX (Phase A)

## Contexte
VEX : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\` (rôle orchestrateur des citizens)
Registre de foi citizens : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\REGISTRY.yaml`

## Mesures
- HEAD VEX : `8557163db87317fc78f0518097ec1d60b0ff2f49`
- vex.yaml sub-manifests : **6** (strates L0-CANON, L1-INFRA, L2-PLATFORM, L3-CITIZENS, L4-TOOLS, uncategorized)
- vex.yaml entry_count Somme : **190**
- CITIZENS REGISTRY déclaré : **98** ; réelles : **108** ; écart **10**
- Registre de foi déclaré : **CITIZENS\REGISTRY.yaml** (VEX l'orchestre, ne le duplique pas)

## Hashes
- vex.yaml : `A6B91EC48FFBA861B38300AA0226FF40B825F0EBCD6EA959EAD2E3DA03E5E734`
- CITIZENS REGISTRY.yaml : `316F93285411438107763D014D449E17F6619A79504A88F4618475D1EF1156D2`

## Complément prouvé (T-5)
VEX (orchestrateur) + CITIZENS\REGISTRY.yaml (registre de foi) forment le couple source de vérité des citizens. vex.yaml indexe les sub-manifests par strate (190 entrées) ; le registre de foi liste les citizens (98 déclaré / 108 réelles).

## Statut
T-5 terminée — lecture seule, preuves produites.
