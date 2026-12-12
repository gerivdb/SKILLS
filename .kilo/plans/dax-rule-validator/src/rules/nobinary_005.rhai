// src/rules/nobinary_005.rhai — Règle RULE-NOBINARY-005
// Interdiction de commiter des binaires (*.snapshot, *.pkl, *.db)
!ctx.citizen.path.contains(".snapshot") && !ctx.citizen.path.contains(".pkl") && !ctx.citizen.path.contains(".db")
