# T-3 Preuve — PRIMUS (Phase A)

## Contexte
Dépôt PRIMUS : `D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS`
Registre des primitives : `D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS\REGISTRY.yaml`
Répertoire primitives : `D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS\primitives\`

## Mesures
- HEAD PRIMUS : `22621111636e31e005d7b215867a70292e59d383` (conforme contexte)
- Éléments non committés : **5**
- Primitives déclarées (`- name:` dans REGISTRY.yaml) : **33**
- Primitives absentes (nommées, contexte) : **9** — registry-loader, phi-calc, workflow-runner, dag-query, meta-detector, meta-planner, meta-executor, meta-trace, S0-meta-detection
- Primitives présentes : **24** (dérivé 33 − 9, contexte plan)
- Comptage fichier .py brut dans primitives/*/ : **25** (écart définition "présente" à clarifier, voir note)
- Hash REGISTRY.yaml : `5D0772964FCE7AC4707977E80C704B5F0E4AF7B2234795ECE7315D7049ADC276`

## Répartition .py par catégorie (1 niveau)
formatting=1, logic=14, parsing=4, validation=6, autres=0

## Écarts nommés (T-3)
1. déclarées(33) vs présentes-context(24) = **9** = nombre absentes nommées
2. déclarées(33) vs .py-brut(25) = **8** (écart de définition, non = absentes)
3. .py-brut(25) vs présentes-context(24) = **1** (différence de définition)

## Note
La notion de "primitive présente" n'est pas univoque (fichier .py vs catégorie implémentée). À figer en T-14 (IDs stables).

## Statut
T-3 terminée — lecture seule, preuves produites.
