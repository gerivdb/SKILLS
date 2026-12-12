// src/rules/noheadless_007.rhai — Règle RULE-NOHEADLESS-007
// Interdiction de --headless sauf ordre explicite écrit de l'utilisateur
!ctx.citizen.entry_point.contains("--headless") && !ctx.citizen.path.contains("headless") && !ctx.citizen.path.contains("Headless")
