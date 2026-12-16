# Checklist de vérification factuelle (factual-verification)

## Avant toute déclaration de statut « terminé »

### 1. Lecture brute du fichier cible
- Chemin exact fourni par l'utilisateur (explicit-path-compliance)
- Contenu lu intégralement via `read`, pas de résumé textuel
- Fichier : `______________________________________`

### 2. Recalcul du hash SHA-256
- Hash déclaré : `______________________________________`
- Hash recalculé : `______________________________________`
- Concorde : [ ] Oui [ ] Non

### 3. Timestamp UTC
- Timestamp présent : [ ] Oui [ ] Non
- Format ISO-8601 UTC : `______________________________________`
- Cohérent avec l'heure système : [ ] Oui [ ] Non

### 4. Code de sortie de validation
- Commande exécutée : `______________________________________`
- Code de sortie : `__________` (0 = succès)
- Aucun fallback allow : [ ] Oui [ ] Non

### 5. Interdiction d'auto-référence
- Le hash du fichier n'est pas stocké dans son propre frontmatter : [ ] Oui [ ] Non

### 6. Déclaration de statut
- Statut déclaré : `______________________________________`
- Preuve matérielle opposable : [ ] Oui [ ] Non

## Résultat
- [ ] TERMINÉ — toutes les preuves vérifiées
- [ ] BLOQUÉ — preuve manquante ou incohérente
