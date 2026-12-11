// src/rules/swarm_006.rhai — Règle RULE-SWARM-006
// Vérification SWARM (swarm_check.py --reserve) avant toute action sur un repo
ctx.citizen.id != "CLINE-DEV" && ctx.citizen.id != "SWARM_LEASE_MANAGER" || ctx.citizen.rules_ref.contains("RULE-SWARM-006")
