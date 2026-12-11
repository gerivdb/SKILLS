---
type: SKILL
name: gericode-v911-upgrade
description: Passage de GeriCode V9.10 a V9.11. Encapsule les preuves empiriques JERICHO KILOCYDE, les 3 skills crees, la rotation sequentielle validee et le WAL 0x243 scelle.
version: 1.0.0
intent_hash: 0xGERICODE_V911_UPGRADE_20261024
---
# Skill GeriCode V9.11 — Mise a niveau depuis V9.10

## Quand utiliser ce skill
- Pour passer de V9.10 a V9.11 sur GeriCode
- Pour activer les capacites prouvees par les experiences JERICHO KILOCYDE
- Pour utiliser les 3 skills crees (rotation AM, callbacks V9.10, WAL 0x243)
- Pour travailler en mode THINK DO CHECK avec WAL 0x243 scelle

## Ameliorations V9.10 vers V9.11
1. Memoire unifiee prouvee : 28 experiences, callbacks JSON lus et ecris sans collision disque
2. Rotation sequentielle validee : C1 vers C2 vers C3 sans perte de donnees, budget RAM respecte
3. WAL 0x243 scelle : RC=0 a chaque passage, integrite tracee
4. Trois skills crees dans SKILLS L4 : kilocode-agent-manager-rotation, gericode-v910-callbacks, wal-0x243-integrite
5. Fail-safe JERICHO confirme : isolation worktrees, detection callback corrompu

## Methodes faisables en V9.11
- Bus JSON V9.10 via .kilo/session_callbacks/
- Rotation stop/start sessions Agent Manager
- Verification WAL python scripts/verify_wal_sha256.py
- Prompt inter-agent asynchrone
- Worktree physique comme isolateur entre couloirs

## No-go zones V9.11
- 3eme session Agent Manager simultanee quand RAM en dessous de 8 Go
- Parametre none ou None dans agent_manager (utiliser null, false, [])
- Commit sur main sans verification WAL prealable RC=0
- Modification manuelle de .kilo/agent-manager.json
- Push vers origin sans verification git log origin/main prealable

## Modes d'emploi
1. Verifier budget RAM avant toute session Agent Manager
2. Injecter callback JSON V9.10 dans .kilo/session_callbacks/
3. Verifier WAL avant et apres chaque operation
4. Effectuer rotation sequentielle si necessaire
5. Sceller WAL avec commit docs(wal): <description>

## References
- references/changelog-v910-to-v911.md : differences entre V9.10 et V9.11
- references/proofs-v911.md : preuves des 28 experiences
- references/skills-v911.md : liste des 3 skills associes
