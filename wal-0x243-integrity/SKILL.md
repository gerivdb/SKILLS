---
type: SKILL
name: wal-0x243-integrity
description: Verification d integrite du journal d ecriture anticipee WAL 0x243. Script verify_wal_sha256.py, sceau G-PROOF, RC=0, traceabilite multi-auteur, immuabilite.
version: 1.0.0
intent_hash: 0xWAL_0x243_INTEGRITY_20261024
---
# Skill WAL 0x243 Integrite

## Quand utiliser
- Avant tout commit sur main ou branche de couloir
- Apres toute operation inter-couloir (rotation, callback, merge)
- Pour confirmer l'absence d entropie (H=0.0) et de friction (F=0.0)
- Pour sceller le WAL apres une sequence d operations

## Commande de verification
python scripts/verify_wal_sha256.py
- Retour attendu : RC=0, [G-PROOF] OK — sceaux WAL coherents
- En cas d echec : RC != 0, violation d integrite detectee

## Procedure de scellement WAL
1. Executer python scripts/verify_wal_sha256.py -> confirmer RC=0
2. Committer le fichier WAL/0x243.log modifie
3. Message de commit : docs(wal): <description>
4. Verifier le hook [G-PROOF] OK dans la sortie git

## No-go zones
- Commit sans verification WAL prealable
- Modification manuelle de .kilo/agent-manager.json (gere par l extension)
- Push vers origin/main sans verification git log origin/main prealable

## Methodes faisables
- WAL multi-auteur (plusieurs couloirs ecrivent sequentialement)
- WAL scellement force apres operations multi-couloirs
- Recuperation post-crash (WAL immuable et verifiable)
- Traceabilite complete (IntentHash, timestamps, source_id)

## Reférences
- references/verification-procedure.md : procedure detaillee
