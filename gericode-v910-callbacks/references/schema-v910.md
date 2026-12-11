# Schema V9.10 — Callbacks GeriCode

## Champs obligatoires
- schema_version (string) : 9.10
- execution_mode (string) : @real, @plan, ou @simulation
- mission_id (string) : Identifiant unique de la mission
- status (string) : sent, completed, failed
- g_proof (string) : PASSED, INVALID, PENDING

## Champs optionnels
- from (string) : Couloir emetteur
- to (string ou array) : Couloir recepteur(s)
- auto_dispatched (boolean) : Envoi automatique
- artifacts (array[string]) : Chemins des artefacts produits
- verified_artifacts (array[string]) : Artefacts verifies
- verifications (object) : Details de verification (g_proof, rc)
- timestamp (string) : Horodatage compact (yyyyMMdd_HHmmss)
- sent_at (string) : ISO-UTC complet
- next_hint (string) : Instruction pour le destinataire

## Exemple de callback valide
{
  "schema_version": "9.10",
  "execution_mode": "@real",
  "mission_id": "MISSION-TEST-001",
  "from": "corridor-2",
  "to": ["corridor-3"],
  "status": "sent",
  "auto_dispatched": true
}
