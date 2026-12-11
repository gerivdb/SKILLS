# Procedures detaillees — Rotation Agent Manager

## Etape 1 — Audit pre-rotation
agent_manager action=list
# Verifier sections[].id, sessions[].id, activity

## Etape 2 — Suspension du couloir source
agent_manager action=stop -sessionID ID
# Verifier que la session est retiree de la liste

## Etape 3 — Activation du couloir cible
agent_manager action=prompt -sessionID ID -prompt INSTRUCTION
# Le prompt est mis en queue si la session est busy

## Etape 4 — Post-rotation
python scripts/verify_wal_sha256.py
# Confirmer RC=0, F=0.0, H=0.0
