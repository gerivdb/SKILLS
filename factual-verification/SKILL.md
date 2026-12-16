---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xFACTUAL_VERIFICATION_20261215
name: factual-verification
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Vérification factuelle avant déclaration « terminé » — lecture brute du fichier cible, recalcul hash SHA-256, timestamp UTC, code de sortie 0.
trigger: "déclaration terminé, validation livrable, preuve matérielle"
---

# Skill factual-verification

## Objet
Valider qu'une déclaration de statut terminé est prouvée sur disque, sans auto-référence ni inférence à partir d'un résumé textuel.

## Checklist obligatoire avant tout statut terminé
- [ ] Lecture brute du fichier cible (`read` sur le path exact)
- [ ] Recalcul du hash SHA-256 du contenu et comparaison avec le hash déclaré
- [ ] Vérification du timestamp UTC présent et cohérent (ISO-8601)
- [ ] Code de sortie 0 de la commande de validation
- [ ] Interdiction d'auto-référence : le hash du fichier ne doit pas être stocké dans le frontmatter du même fichier

## Livrable
`factual-verification-checklist.md`

## Référence ADR
- Règle : Filesystem Proof Over CLI Negative
- Règle : No Silent Import Masking
- Référence ADR : ADR-2026-09-28-001-FILESYSTEM-PROOF-OVER-CLI-NEGATIVE
