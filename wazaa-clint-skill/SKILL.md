# SKILL — wazaa-clint-skill

## Description
Compétence L4 de client WAZAA pour la publication et la souscription d'événements sur le bus système Cline ↔ Kilo ENV2. Permet à Cline d'émettre ses intentions (cline.dev.start, cline.blocked, cline.gateway.switch, etc.) et de réagir aux événements publiés par les autres citizens (kiva.ci.result, code.review.result, merge.validated, kilo.session.close, gap.scan.result).

## Rôle
Client WAZAA pour Cline Developer (CLINE-DEV). Fournit les opérations `publish` et `subscribe` sur le bus WAZAA, avec persistance durable des événements critiques et signature cryptographique (intent_hash + timestamp_utc).

## Capacités
- `wazaa_clint_publish` : publier un événement WAZAA sur le bus
- `wazaa_clint_subscribe` : souscrire aux événements d'un type donné
- `wazaa_clint_event_signature` : signer un événement critique avec intent_hash + timestamp_utc
- `wazaa_clint_durable_queue` : gérer la file d'attente persistante des événements non consommés

## Déclencheurs (invoke_when)
- `wazaa_clint_publish`, `wazaa_clint_subscribe`, `wazaa_clint_durable_queue`, `wazaa_clint_event_signature`

## Dépendances
- `WAZAA` (bus système, fichier journal local)
- `CITIZENS.yaml` (registre des citizens pour vérification des signatures)

## Fichiers
- `wazza_client.py` : implémentation du client WAZAA
- `tests/test_wazza_client.py` : tests unitaires

## Gouvernance
- Préfixe de commit `[GOV]`
- Règle ADR-2026-12-07-001 (CDP sur Profil 2 uniquement si applicable)
- Règle L20 (pas de Get-ChildItem -Recurse sans windows-search / Everything)
- IntentHash : `0xWAZZA_CLINT_SKILL_20261210`
