# M3 Skill — Règles de transition KEPT / TRANSFORMED / REJECTED (Champion P5)
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: L2-PLATFORM | Type: SKILL | Version: 1.0
IntentHash: 0xCHAMPION_TRANSITION_RULES_20261202

## Définition
Primitive de compétence atomique pour décider de la promotion d'un shard (champion) selon le modèle de l'agent champion d'auto-dev (PRD-017 / MOC-022). Applique les seuils phi_cps, coverage delta, et produit une décision KEPT / TRANSFORMED / REJECTED. Conforme au cycle P1→P7 d'auto-dev (Phase P5 — Champion promotion + FLUX D4 gate).

## Prérequis
- Schéma JSON `champion_transition_rules.json` valide
- Accès au registre DAX (shard_supreme_registry) pour le shard candidat
- Accès au graphe causal KG-CAUSAL pour le trit_vector
- Accès aux seuils phi_cps (RUNTIME/thresholds.yaml)

## Contrat JSON (champion_transition_rules.json)
L'agent champion produit un document JSON conforme au schéma :
- `candidate_id`, `cycle_id`, `phase`, `playground`, `session_id`
- `score`, `uae_score`, `coverage`, `lint_errors_new`, `delta`
- `trit_vector` : vecteur ternaire PLIX [t1, t2, t3] (valeurs -1, 0, 1)
- `diff0_escalate`, `diffscope_entropy`
- `decision` : "KEPT" / "TRANSFORMED" / "REJECTED"
- `reason` : texte de justification
- `transformation` : description de la transformation si TRANSFORMED, null sinon
- `utc_timestamp`, `intent_hash`, `proof_hash_sha256`

## Seuils de décision

### Seuil phi_cps (PRD-017 / MOC-022)
- Valeur cible : 5.040
- Tolérance : ±0.05
- Si |score - 5.040| > 0.05 → REJECTED

### Seuil coverage delta (PRD-MOC-Adaptive-Thresholds-Calibration-2026-09-29)
- Valeur cible : 0.80
- Si coverage < 0.80 → REJECTED

### Décision par score
- score >= 0.8 → TRANSFORMED (intuition transformée en principe)
- 0.5 <= score < 0.8 → KEPT (intuition conservée telle quelle)
- score < 0.5 → REJECTED (intuition rejetée)

## Gestes (séquence atomique, une passe)

### GESTE-1 — Recevoir le candidat champion
Entrée : candidat du cycle P1→P7 (shard_id, score, uae_score, coverage, delta, trit_vector, diff0_escalate, diffscope_entropy).

### GESTE-2 — Vérifier le seuil phi_cps
Calculer |score - 5.040|. Si > 0.05 → REJECTED.

### GESTE-3 — Vérifier le seuil coverage delta
Si coverage < 0.80 → REJECTED.

### GESTE-4 — Décider selon le score
- score >= 0.8 → TRANSFORMED
- 0.5 <= score < 0.8 → KEPT
- score < 0.5 → REJECTED

### GESTE-5 — Déterminer la transformation
Si TRANSFORMED : générer une description de transformation basée sur le trit_vector et l'entropie diffscope.
Sinon : transformation = null.

### GESTE-6 — Émettre le JSON conforme au contrat
Produire le document JSON complet avec hash SHA-256 de preuve d'intégrité.

## Règles d'or
- Une seule passe par exécution (pas de boucle infinie)
- Lecture seule : aucune modification du shard candidat
- Hash SHA-256 côté Python uniquement (jamais de délégation à un LLM)
- FLUX D4 gate : une décision TRANSFORMED nécessite une validation HITL avant merge
- BDCP : clapet fermé, accès exclusivement via CDP port 9222 ou lecture disque

## Fichiers associés
| Fichier | Chemin absolu |
|---------|--------------|
| Contrat JSON | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\schemas\champion_transition_rules.json` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-shard-critic-adapter\SKILL.md` (référence croisée) |
| Référence auto-dev | `D:\DO\WEB\TOOLS\L2-PLATFORM\auto-dev\agents\champion.py` |
| Référence auto-dev | `D:\DO\WEB\TOOLS\L2-PLATFORM\auto-dev\agents\champion_phase4.py` |

## Hash de ce skill
Horodatage: 2026-12-02T03:47:00Z | WAL: 0x243 | IntentHash: 0xCHAMPION_TRANSITION_RULES_20261202
