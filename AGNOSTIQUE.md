# Convention agnostique multi-env

Arbitrage Geri du 2027-01-01 : repos agnostiques, pas de hard code,
métamapping capacités vers implémentations par environnement.

Les contrats et registres de ce repo désignent les emplacements par
variables résolues par le descripteur de l'environnement courant, jamais
par chemin machine en dur :

- `${ECOS_ROOT}` : racine des strates de l'écosystème dans l'environnement.
- `${ECOS_WEB}` : parent de la racine des strates.
- `${DEVTOOLS_HUB}` : hub d'outils de développement, exception déclarée
  de l'environnement propriétaire, non relocalisable dans cet environnement.
- `${CHROME_BIN}` : binaire navigateur, capacité résolue par environnement.

L'historique et les rapports décrivent une machine réelle à une date
réelle : ils sont exemptés de dé-hardcode, leur valeur est la preuve.
Statut proposed, non canonique sans vérification ENV2.
