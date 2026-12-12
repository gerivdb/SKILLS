---
type: SKILL
name: kilocode-agent-manager-rotation
description: Rotation sequentielle des couloirs Agent Manager sous contrainte RAM ENV2. Procedures suspension reactivation, stop start, prompts inter-agent, budget max 2 sessions, WAL 0x243 traceabilite.
version: 1.0.0
intent_hash: 0xKILCODE_AM_ROTATION_20261024
---
# Skill Rotation sequentielle Agent Manager ENV2

## Quand utiliser
- Avant toute creation session Agent Manager sur ENV2
- Pour rotation sequentielle entre couloirs C1 C2 C3
- Pour gerer budget RAM max 2 sessions simultanees
- Pour arreter reactiver sessions AM sans perte d etat worktree

## Budget RAM
Verifier avant lancement :
Get-CimInstance Win32_OperatingSystem
Si RAM libre > 8 Go : max 4 sessions
Si RAM libre < 8 Go : max 2 sessions
Si RAM libre < 4 Go : max 1 session

# Skill Rotation sequentielle Agent Manager ENV2

## Quand utiliser
- Avant toute creation session Agent Manager sur ENV2
- Pour rotation sequentielle entre couloirs C1 C2 C3
- Pour gerer budget RAM max 2 sessions simultanees
- Pour arreter reactiver sessions AM sans perte d etat worktree

## Budget RAM
Verifier avant lancement :
Get-CimInstance Win32_OperatingSystem
Si RAM libre au-dessus de 8 Go : max 4 sessions
Si RAM libre en-dessous de 8 Go : max 2 sessions
Si RAM libre en-dessous de 4 Go : max 1 session

## Rotation C1 C2 C3
1. Arreter la session AM du couloir source : agent_manager action=stop -sessionID ID
2. Activer le couloir cible : agent_manager action=prompt -sessionID ID -prompt INSTRUCTION
3. Verifier integrite WAL : python scripts/verify_wal_sha256.py
4. Confirmer F=0.0, H=0.0

## Prompt inter-agent
Un prompt envoye a une session busy est mis en queue et traite des quelle passe en idle.

## Stop et reactivation
- Arreter : agent_manager action=stop -sessionID ID
- Reactiver : nouvel agent_manager avec mode worktree ou local sur la branche existante

## No-go zones
- 3eme session AM simultanee quand RAM en-dessous de 8 Go (max 2 sessions)
- Parametre none ou None dans agent_manager (utiliser null, false, [])
- Commit sur main sans verification WAL prealable RC=0

## Methodes faisables validees
- Bus JSON V9.10 via .kilo/session_callbacks/
- WAL 0x243 comme source de verite RC=0
- Rotation stop/start sessions AM
- Worktree physique comme isolateur entre couloirs
- Prompt inter-agent asynchrone

## Reférences
- references/procedures-rotation.md : procedures detaillees pas a pas

