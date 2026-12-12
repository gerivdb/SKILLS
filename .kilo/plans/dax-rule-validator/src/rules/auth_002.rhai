// src/rules/auth_002.rhai — Règle RULE-AUTH-002
// Interdiction d'utiliser des profils Chromium temporaires ou headless
!ctx.citizen.path.contains("C:\\Temp") && !ctx.citizen.path.contains("C:/Temp") && !ctx.citizen.path.contains("tmp") && !ctx.citizen.path.contains("Temp") && !ctx.citizen.path.contains("sandbox") && !ctx.citizen.path.contains("Sandbox") && !ctx.citizen.entry_point.contains("--headless")
