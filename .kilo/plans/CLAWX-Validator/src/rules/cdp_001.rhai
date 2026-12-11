// src/rules/cdp_001.rhai — Règle RULE-CDP-001
// Toute opération CDP agentique sur le Profil 2 uniquement (port 9222)
if ctx.citizen.path.contains("Temp") || ctx.citizen.path.contains("temp") {
    false
} else if ctx.citizen.id == "CLINE_CDP_NAVIGATOR" || ctx.citizen.id == "CLINE" {
    ctx.citizen.entry_point.contains("launch_profile2") || ctx.citizen.entry_point.contains("Profile 2")
} else {
    true
}
