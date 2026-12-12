// src/rules/mod.rs — Module des règles invariantes
// Charge les scripts .rhai depuis le répertoire spécifié

/// Charge tous les scripts .rhai depuis le répertoire spécifié
/// Retourne un Vec de (rule_id, script_content)
pub fn load_rules(rules_dir: &std::path::Path) -> Result<Vec<(String, String)>, Box<dyn std::error::Error>> {
    let mut rules = Vec::new();

    let rule_files = [
        ("RULE-CDP-001", "cdp_001.rhai"),
        ("RULE-AUTH-002", "auth_002.rhai"),
        ("RULE-GOV-003", "gov_003.rhai"),
        ("RULE-NOFORCE-004", "noforce_004.rhai"),
        ("RULE-NOBINARY-005", "nobinary_005.rhai"),
        ("RULE-SWARM-006", "swarm_006.rhai"),
        ("RULE-NOHEADLESS-007", "noheadless_007.rhai"),
        ("RULE-PATH-008", "path_008.rhai"),
    ];

    for (rule_id, file_name) in rule_files.iter() {
        let path = rules_dir.join(file_name);
        if path.exists() {
            let content = std::fs::read_to_string(&path)?;
            rules.push((rule_id.to_string(), content));
        } else {
            eprintln!("[DAX-RULE] AVERTISSEMENT : Fichier règle introuvable : {:?}", path);
        }
    }

    Ok(rules)
}
