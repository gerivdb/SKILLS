# Checklist outillage natif (native-tool-discipline)

## Avant chaque opération

### 1. L'opération est-elle atomique ?
- [ ] 1 action, 1 outil, 1 fichier cible
- [ ] Pas de scan récursif multi-dossier
- [ ] Pas de traitement multi-repo en une commande

### 2. L'outil natif Kilo est-il utilisable ?
- [ ] `read` pour lecture
- [ ] `write` pour création
- [ ] `edit` pour modification
- [ ] `glob` pour recherche de fichiers
- [ ] `grep` pour recherche de contenu

### 3. Si bash est nécessaire
- [ ] Commande < 3 lignes
- [ ] Pas de regex Unicode complexe
- [ ] Pas de pipeline long
- [ ] Appel PowerShell isolé via `cmd /c` si nécessaire

### 4. Si task agent est envisagé
- [ ] Sous-problème atomique (1 fichier, 1 question, 1 réponse)
- [ ] Pas de recherche multi-fichiers ou multi-repo
- [ ] Prompt court avec fichier exact à analyser

### 5. Résultat vérifiable
- [ ] Code de sortie 0 attendu
- [ ] Preuve matérielle (hash SHA-256, timestamp UTC)
- [ ] Étape suivante peut démarrer proprement

## Résultat
- [ ] OK — opération via outil natif ou bash atomique
- [ ] BLOQUÉ — opération trop complexe, décomposer d'abord
