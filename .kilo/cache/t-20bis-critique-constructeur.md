# T-20bis — Critique indépendante du modèle (agent distinct constructeur) (Phase B)

## Posture
Critique constructive depuis une perspective de constructeur (celui qui implémenterait le modèle), distincte de l'analyseur de T-17.

## Points de vigilance constructeur
1. La source unique "disque" (512 skills) est fragile : le disque contient des dossiers vides (0 SKILL.md) et des SKILL.md sans frontmatter cohérent. Imposer le disque comme SOT sans nettoyage前 propagera le bruit.
2. La relation skills↔citizens n'est pas prouvée (R7, R8). Tout modèle prétendant la gérer est prématuré.
3. Les 10 doublons MANIFEST incluent des triplicats (m3-notebook-workspace-registrar x3) — signe d'un outil d'auto-enregistrement défaillant, pas d'un problème de registre statique.
4. Le cycle de vie "publié ENV0 = git push" requiert un remote ENV0 configuré et un GO Geri ; sans cela le cycle s'arrête à committé ENV2.

## Recommandation constructeur
Avant toute réparation : (a) scanner les frontmatter SKILL.md pour fiabiliser les IDs, (b) prouver R7/R8 par lecture ciblée, (c) figer le remote ENV0. Puis seulement appliquer les réparations de T-20 sous GO Geri.

## Statut
T-20bis terminée — conception, lecture seule.
