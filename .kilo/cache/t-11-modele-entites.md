# T-11 — Modèle entités (Phase B)

## Entités du modèle (chacun un seul sens)
| Entité | Sens unique | Champ d'identité |
|--------|-------------|------------------|
| skill | Capacité réutilisable indexée dans le registre SKILLS | id (SKILL.md frontmatter / REGISTRY.yaml) |
| citizen | Processus résident déclaré sous VEX (vex.yaml / CITIZENS\REGISTRY.yaml) | name (registre de foi CITIZENS\REGISTRY.yaml) |
| primitive | Brique fonctionnelle de PRIMUS (REGISTRY.yaml + primitives/) | name (PRIMUS REGISTRY.yaml) |
| design | Artefact de conception unifié-design (L0-CANON) | fichiers sous designs/ / engineering/ / paradigmes/ |
| engine | Moteur d'exécution/runtime (ex: VEX orchestrateur) | nom du moteur + instance VEX |

## Règle
Chaque entité a exactement un registre source de vérité (SOT). Pas de duplication de registre. Pas de nouveau registre créé (Phase A–B lecture seule/conception).

## Statut
T-11 terminée — conception, lecture seule.
