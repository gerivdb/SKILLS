# T-49 Preuve — Clone illégitime définition proposée cas SKILLS (Phase E)

## Définition proposée (en attente validation Geri)
Un "clone illégitime" = un clone git d'un dépôt référencé dans known_repositories.yaml (ou écosystème) qui :
- est situé hors strate L* (chemin ne commençant pas par D:\DO\WEB\TOOLS\L[0-6]\ ), ET/OU
- n'est pas enregistré dans known_repositories.yaml (local_path manquant ou non conforme), ET/OU
- a une tête divergente du canonique sans synchronisation justifiée.

## Application cas SKILLS (T-26)
- D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS : canonique, strate L4, HEAD fc933b8e, 512 SKILL.md → légitime.
- D:\DO\WEB\TOOLS\SKILLS : hors strate (sous TOOLS, pas de L*), HEAD a6b592bc (divergent), 464 SKILL.md → candidat clone illégitime per définition proposée.
- D:\DO\WEB\SKILLS : n'existe pas.

## Statut
Définition proposée uniquement, pas de suppression (pas de GO Geri, définition "clone illégitime" en attente Geri per contexte).
