# Template de PR pré-approuvé — BDCP feat/*

Ce template est utilisé pour toutes les PR créées sur des branches `feat/*`
dans le cadre du chemin doré BDCP (zone verte HOTL, pas de HITL requis).

## Titre

`feat(bdcp): <description courte>`

## Description

Cette PR implémente une opération de gouvernance BDCP sur une branche feature.
Elle est pré-approuvée selon l'ADR `ADR-BDCP-FEAT-AUTOPUSH-20261217` (zone verte,
pas de clapet BDCP requis).

## Checklist

- [ ] Branche `feat/*` (pas de push direct sur `main`)
- [ ] Commit non forcé (pas de `--force`)
- [ ] Niveau de risque vert (engine `engines/bdcp-risk-engine.py`)
- [ ] Entrée d'audit enregistrée (`engines/bdcp-audit-engine.py`)
- [ ] Entrée métrique enregistrée (`engines/bdcp-metrics-engine.py`)
- [ ] Aucun mot-clé BDCP requis (zone verte HOTL)

## Liens

- ADR d'exception : `GOVERNANCE-HUB/ADR/ADR-BDCP-FEAT-AUTOPUSH-20261217.md`
- Niveaux de risque : `GOVERNANCE-HUB/ADR/ADR-BDCP-RISK-LEVELS-20261217.md`
- Liste blanche : `GOVERNANCE-HUB/ADR/ADR-BDCP-EXCEPTION-LIST-20261217.md`
- Liste rouge : `GOVERNANCE-HUB/ADR/ADR-BDCP-RED-LIST-20261217.md`
