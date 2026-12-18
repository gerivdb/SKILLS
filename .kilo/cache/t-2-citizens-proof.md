# T-2 Preuve — CITIZENS (Phase A)

## Contexte
Registre de foi : `CITIZENS\REGISTRY.yaml` (contexte plan).
- VEX : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml`
- CITIZENS registre : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\REGISTRY.yaml`

## Mesures
- vex.yaml sub-manifests (`- file:`) : **6**
- vex.yaml entry_count Somme : **190** (3+3+4+20+2+158 par strate L0/L1/L2/L3/L4/uncategorized)
- CITIZENS REGISTRY.yaml `total_citizens` (déclaré) : **98**
- CITIZENS REGISTRY.yaml `- name:` entrées (réelles) : **108**
- Écart réelles − déclaré : **10**
- HEAD VEX : `8557163db87317fc78f0518097ec1d60b0ff2f49`
- HEAD CITIZENS : `4ef1a9b023cff66a7512e8f3c24dd3cb553d4484`
- HEAD L3-CITIZENS : `0a8dab94fc7b88eb793b2fb714ec4c8c908e09bb`

## Hashes
- vex.yaml : `A6B91EC48FFBA861B38300AA0226FF40B825F0EBCD6EA959EAD2E3DA03E5E734`
- CITIZENS REGISTRY.yaml : `316F93285411438107763D014D449E17F6619A79504A88F4618475D1EF1156D2`

## Écarts nommés (T-2)
1. vex entry_count_sum(190) vs citoyens déclaré(98) = **92**
2. citoyens réelles(108) vs déclaré(98) = **10** (écart compteurs principal)
3. vex sub-manifests(6) vs citoyen entrées — domaines distincts (pas de correspondance 1:1)

## Statut
T-2 terminée — registre de foi = CITIZENS\REGISTRY.yaml, lecture seule, preuves produites.
