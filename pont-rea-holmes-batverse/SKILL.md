# SKILL — pont-rea-holmes-batverse

## Description
Compétence L4 de pont moteur virtuel : relie REA (extraction d'indices), HOLMES (déduction causale) et BATVERSE (simulation d'impact) avant `ROOTX → DAG-3 → KG-CAUSAL → CURX`. Permet de tester virtuellement une arête causale avant injection réelle.

## Rôle
Orchestrer une validation virtuelle en lecture seule + simulation : REA extrait les indices causaux, HOLMES déduit la cause probable, BATVERSE simule l'impact. Le pont n'écrit jamais dans KG-CAUSAL, DAG-3, CURX ni ROOTX. Il produit un verdict `INJECTABLE` / `BLOQUÉ` / `À_REVOIR` avec preuve matérielle (hash SHA-256 + timestamp UTC).

## Capacités exposées
- `test` — Exécute le pont virtuel sur une arête REA donnée et produit un verdict

## Déclencheurs (invoke_when)
- `pont-rea-holmes-batverse` — Avant toute injection d'arête causale dans KG-CAUSAL/CURX
- `test-arête-causale` — Validation virtuelle préalable à l'injection REA→ROOTX→DAG-3

## Dépendances
- `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\inject_rea_causal_edge.py` — indices REA
- `D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES\src\engines\causal_engine.py` — déduction causale HOLMES
- `D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE\core\verse_causal.py` — VerseCausalEngine BATVERSE (simulation d'impact causal)
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL` — graphe causal (lecture seule)
- `D:\DO\WEB\TOOLS\L2-PLATFORM\DAG-3` — instructions TALEX (lecture seule)

## Règles de gouvernance
- **Aucune écriture** dans KG-CAUSAL, DAG-3, CURX, ROOTX depuis ce pont (lecture seule + simulation)
- HITL requis avant toute injection réelle (le pont ne fait que valider virtuellement)
- Hash SHA-256 + timestamp UTC sur le verdict
- Zéro écriture dans L0-CANON ni NEXUS
- BATVERSE n'est pas référencé dans known_repositories.yaml (lacune SOT à signaler — le chemin absolu est utilisé par explicit-path-compliance)

## Fichiers
- `pont_engine.py` — Orchestrateur du pont (lecture + simulation via le vrai VerseCausalEngine BATVERSE)
- `validation-causale-virtuelle.json` — Résultat du test virtuel (généré)

## Gouvernance
- Préfixe de commit `[PONT]` pour toute modification
- IntentHash : 0xPONT_REA_HOLMES_BATVERSE_20261215
