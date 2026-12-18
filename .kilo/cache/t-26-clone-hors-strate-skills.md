# T-26 Preuve — Clone hors strate SKILLS (Phase C)

## Deux emplacements prouvés
| Emplacement | Chemin | Strate | HEAD | Branche | SKILL.md (1 niv.) | Non commit |
|-------------|--------|--------|------|---------|-------------------|------------|
| Canonique (strat L4) | D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS | L4-TOOLS | fc933b8e718eb13ba2685697fa0b314df43e3ba2 | main | 512 | 12 |
| Hors strate | D:\DO\WEB\TOOLS\SKILLS | hors L* | a6b592bc164b8e0e0724d2a0ee492a282da04654 | main | 464 | 2 |

## Constat
- D:\DO\WEB\SKILLS : n'existe pas (False).
- D:\DO\WEB\TOOLS\SKILLS : existe, est un git repo (clone hors strate L*, sous TOOLS mais sans préfixe L).
- Têtes divergentes (a6b592bc ≠ fc933b8e) → les deux clones ne sont pas synchronisés.
- Écart SKILL.md : 512 − 464 = 48.

## Règle clone-causal-prevention
Clone hors strate L* détecté. Pas d'action de suppression (attend définition "clone illégitime" par Geri + GO). Documenté en l'état.

## Statut
T-26 terminée — lecture seule, preuves produites.
