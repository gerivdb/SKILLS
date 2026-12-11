// src/validator.rs — Moteur de validation Rhai
// Charge et exécute les scripts .rhai contre les données DAX

use crate::dao::{Dao, Citizen, Rule};
use rhai::{Engine, serde::to_dynamic};
use serde_json::json;
use std::path::Path;

/// Résultat de validation d'une règle pour un citizen
#[derive(Debug, Clone)]
pub struct RuleResult {
    pub rule_id: String,
    pub citizen_id: Option<String>,
    pub passed: bool,
    pub message: Option<String>,
    pub severity: String,
}

/// Résultat global de validation
#[derive(Debug, Clone)]
pub struct ValidationResult {
    pub passed: bool,
    pub results: Vec<RuleResult>,
}

/// Moteur de validation
pub struct Validator {
    dao: Dao,
    rules: Vec<Rule>,
    engine: Engine,
}

impl Validator {
    pub fn new(dao: Dao, rules: Vec<Rule>) -> Self {
        let engine = Engine::new();
        Validator { dao, rules, engine }
    }

    /// Valide tous les citizens contre toutes les règles
    pub fn validate_all(&self) -> ValidationResult {
        let citizens = match self.dao.get_all_citizens() {
            Ok(c) => c,
            Err(e) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: "SYSTEM".to_string(),
                        citizen_id: None::<String>,
                        passed: false,
                        message: Some(format!("Erreur lecture citizens: {}", e)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let all_rules = match self.dao.get_all_rules() {
            Ok(r) => r,
            Err(e) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: "SYSTEM".to_string(),
                        citizen_id: None::<String>,
                        passed: false,
                        message: Some(format!("Erreur lecture règles: {}", e)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let mut results = Vec::new();

        for citizen in &citizens {
            let citizen_rules = self.get_citizen_rule_ids(citizen);
            for rule_id in &citizen_rules {
                let rule = all_rules.iter().find(|r| r.rule_id == *rule_id);
                if let Some(rule) = rule {
                    let result = self.validate_rule_for_citizen(rule, citizen);
                    results.push(result);
                }
            }
        }

        let passed = results.iter().all(|r| r.passed);
        ValidationResult { passed, results }
    }

    /// Valide une règle spécifique (optionnellement pour un citizen spécifique)
    pub fn validate_rule(&self, rule_id: &str) -> ValidationResult {
        let all_rules = match self.dao.get_all_rules() {
            Ok(r) => r,
            Err(e) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: rule_id.to_string(),
                        citizen_id: None::<String>,
                        passed: false,
                        message: Some(format!("Erreur lecture règles: {}", e)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let rule = match all_rules.iter().find(|r| r.rule_id == rule_id) {
            Some(r) => r.clone(),
            None => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: rule_id.to_string(),
                        citizen_id: None::<String>,
                        passed: false,
                        message: Some(format!("Règle {} introuvable", rule_id)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let citizens = match self.dao.get_all_citizens() {
            Ok(c) => c,
            Err(e) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: rule_id.to_string(),
                        citizen_id: None::<String>,
                        passed: false,
                        message: Some(format!("Erreur lecture citizens: {}", e)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let mut results = Vec::new();
        for citizen in &citizens {
            let citizen_rules = self.get_citizen_rule_ids(citizen);
            if citizen_rules.iter().any(|id| id == rule_id) {
                let result = self.validate_rule_for_citizen(&rule, citizen);
                results.push(result);
            }
        }

        let passed = results.iter().all(|r| r.passed);
        ValidationResult { passed, results }
    }

    /// Valide un citizen spécifique contre toutes ses règles
    pub fn validate_citizen(&self, citizen_id: &str) -> ValidationResult {
        let citizen = match self.dao.get_citizen(citizen_id) {
            Ok(Some(c)) => c,
            Ok(None) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: "SYSTEM".to_string(),
                        citizen_id: Some(citizen_id.to_string()),
                        passed: false,
                        message: Some(format!("Citizen {} introuvable", citizen_id)),
                        severity: "critical".to_string(),
                    }],
                }
            }
            Err(e) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: "SYSTEM".to_string(),
                        citizen_id: Some(citizen_id.to_string()),
                        passed: false,
                        message: Some(format!("Erreur lecture citizen: {}", e)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let all_rules = match self.dao.get_all_rules() {
            Ok(r) => r,
            Err(e) => {
                return ValidationResult {
                    passed: false,
                    results: vec![RuleResult {
                        rule_id: "SYSTEM".to_string(),
                        citizen_id: Some(citizen_id.to_string()),
                        passed: false,
                        message: Some(format!("Erreur lecture règles: {}", e)),
                        severity: "critical".to_string(),
                    }],
                }
            }
        };

        let citizen_rules = self.get_citizen_rule_ids(&citizen);
        let mut results = Vec::new();

        for rule_id in &citizen_rules {
            let rule = all_rules.iter().find(|r| r.rule_id == *rule_id);
            if let Some(rule) = rule {
                let result = self.validate_rule_for_citizen(rule, &citizen);
                results.push(result);
            }
        }

        let passed = results.iter().all(|r| r.passed);
        ValidationResult { passed, results }
    }

    /// Récupère les IDs de règles assignés à un citizen (depuis rules_ref JSON)
    fn get_citizen_rule_ids(&self, citizen: &Citizen) -> Vec<String> {
        match &citizen.rules_ref {
            Some(refs) => {
                serde_json::from_str::<Vec<String>>(refs).unwrap_or_default()
            }
            None => Vec::new(),
        }
    }

    /// Valide une règle spécifique pour un citizen spécifique via Rhai
    fn validate_rule_for_citizen(&self, rule: &Rule, citizen: &Citizen) -> RuleResult {
        // Construire le contexte JSON pour Rhai
        let context = json!({
            "citizen": {
                "id": citizen.id,
                "name": citizen.name,
                "role": citizen.role,
                "stratum": citizen.stratum,
                "status": citizen.status,
                "path": citizen.path,
                "entry_point": citizen.entry_point,
                "intent_hash": citizen.intent_hash,
                "wal_ref": citizen.wal_ref,
                "rules_ref": citizen.rules_ref
            },
            "rule": {
                "id": rule.rule_id,
                "description": rule.description,
                "source_file": rule.source_file,
                "severity": rule.severity
            }
        });

        // Trouver le fichier .rhai correspondant à cette règle
        // Transformer RULE-CDP-001 → cdp_001.rhai (utiliser des underscores)
        let rule_file_name = format!("{}.rhai", rule.rule_id.strip_prefix("RULE-").unwrap_or(&rule.rule_id).to_lowercase().replace('-', "_"));
        let rule_path = Path::new("src/rules").join(&rule_file_name);

        if !rule_path.exists() {
            return RuleResult {
                rule_id: rule.rule_id.clone(),
                citizen_id: Some(citizen.id.clone()),
                passed: false,
                message: Some(format!("Fichier règle introuvable : {:?}", rule_path)),
                severity: rule.severity.clone(),
            };
        }

        let script = match std::fs::read_to_string(&rule_path) {
            Ok(s) => s,
            Err(e) => {
                return RuleResult {
                    rule_id: rule.rule_id.clone(),
                    citizen_id: Some(citizen.id.clone()),
                    passed: false,
                    message: Some(format!("Erreur lecture règle: {}", e)),
                    severity: rule.severity.clone(),
                };
            }
        };

        // Injecter le contexte JSON dans le moteur Rhai
        let mut scope = rhai::Scope::new();
        let dynamic_ctx = to_dynamic(&context).expect("sérialisation JSON vers Rhai");
        scope.push("ctx", dynamic_ctx);

        // Exécuter le script Rhai
        let result = self.engine.eval_with_scope::<rhai::Dynamic>(&mut scope, &script);

        match result {
            Ok(value) => {
                let passed = value.as_bool().unwrap_or(false);
                RuleResult {
                    rule_id: rule.rule_id.clone(),
                    citizen_id: Some(citizen.id.clone()),
                    passed,
                    message: if passed {
                        None
                    } else {
                        Some(format!("Invariante '{}' violée pour citizen {}", rule.description, citizen.id))
                    },
                    severity: rule.severity.clone(),
                }
            }
            Err(e) => {
                RuleResult {
                    rule_id: rule.rule_id.clone(),
                    citizen_id: Some(citizen.id.clone()),
                    passed: false,
                    message: Some(format!("Erreur évaluation règle {}: {}", rule.rule_id, e)),
                    severity: rule.severity.clone(),
                }
            }
        }
    }

    /// Détection de cycle dans le graphe de dépendances M3 (DFS coloriage blanc/gris/noir).
    /// Lit les primitives M3 depuis la base, construit le graphe de dépendances, et
    /// retourne Err(cycle_path) si un cycle est détecté, Ok(()) sinon.
    pub fn detect_m3_cycle(&self) -> Result<(), String> {
        let primitives = match self.dao.get_all_m3_primitives() {
            Ok(p) => p,
            Err(e) => return Err(format!("Erreur lecture primitives M3: {}", e)),
        };

        // Construire la map id -> liste de dépendances (IDs)
        let mut deps: std::collections::HashMap<String, Vec<String>> = std::collections::HashMap::new();
        let mut all_ids: std::collections::HashSet<String> = std::collections::HashSet::new();
        for prim in &primitives {
            all_ids.insert(prim.id.clone());
            let mut list: Vec<String> = Vec::new();
            if let Some(deps_str) = &prim.dependencies {
                if let Ok(arr) = serde_json::from_str::<Vec<String>>(deps_str) {
                    for d in arr {
                        list.push(d.clone());
                        all_ids.insert(d);
                    }
                }
            }
            deps.insert(prim.id.clone(), list);
        }

        // Couleurs : 0 = blanc (non visité), 1 = gris (en cours), 2 = noir (terminé)
        let mut color: std::collections::HashMap<String, u8> = std::collections::HashMap::new();
        for id in &all_ids {
            color.insert(id.clone(), 0);
        }

        fn dfs(
            node: &str,
            deps: &std::collections::HashMap<String, Vec<String>>,
            color: &mut std::collections::HashMap<String, u8>,
            stack: &mut Vec<String>,
        ) -> Result<(), String> {
            match color.get(node) {
                Some(1) => {
                    // Cycle détecté : construire le chemin du cycle
                    let mut cycle = stack.clone();
                    cycle.push(node.to_string());
                    return Err(format!("Cycle M3 détecté : {}", cycle.join(" → ")));
                }
                Some(2) => return Ok(()),
                _ => {}
            }
            color.insert(node.to_string(), 1);
            stack.push(node.to_string());
            if let Some(children) = deps.get(node) {
                for child in children {
                    dfs(child, deps, color, stack)?;
                }
            }
            stack.pop();
            color.insert(node.to_string(), 2);
            Ok(())
        }

        let mut stack: Vec<String> = Vec::new();
        // Trier pour déterminisme
        let mut sorted_ids: Vec<String> = all_ids.into_iter().collect();
        sorted_ids.sort();
        for id in sorted_ids {
            if color.get(&id) == Some(&0) {
                dfs(&id, &deps, &mut color, &mut stack)?;
            }
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::dao::Dao;

    fn build_test_dao() -> Dao {
        let mut dao = Dao::new_in_memory().unwrap();
        dao.conn_mut()
            .execute(
                "CREATE TABLE m3_primitives (id TEXT PRIMARY KEY, name TEXT, type TEXT, description TEXT, capabilities TEXT, invoke_when TEXT, dependencies TEXT, path TEXT, version TEXT)",
                [],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "INSERT INTO m3_primitives (id, name, type, description, capabilities, invoke_when, dependencies, path, version) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)",
                rusqlite::params![
                    "M3_DRIVER", "M3 Driver", "driver", None::<String>,
                    Some(r#"["resolve_target"]"#), Some(r#"["m3driver_cdp"]"#),
                    Some(r#"["M3_TREE", "M3_SYNAPSE"]"#), Some("citizens/m3-driver/"), Some("1.0.0")
                ],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "INSERT INTO m3_primitives (id, name, type, description, capabilities, invoke_when, dependencies, path, version) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)",
                rusqlite::params![
                    "M3_TREE", "M3 Tree", "tree", None::<String>,
                    Some(r#"["acyclic_check"]"#), Some(r#"["m3_tree_validate"]"#),
                    Some(r#"["M3_DRIVER", "M3_BRANCH"]"#), Some("citizens/m3-tree/"), Some("1.0.0")
                ],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "INSERT INTO m3_primitives (id, name, type, description, capabilities, invoke_when, dependencies, path, version) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)",
                rusqlite::params![
                    "M3_BRANCH", "M3 Branch", "branch", None::<String>,
                    Some(r#"["m3_attach"]"#), Some(r#"["m3_branch_attach"]"#),
                    Some(r#"["M3_DRIVER"]"#), Some("citizens/m3-branch/"), Some("1.0.0")
                ],
            )
            .unwrap();
        dao
    }

    #[test]
    fn test_m3_cycle_detection() {
        let mut dao = build_test_dao();
        let rules: Vec<crate::dao::Rule> = Vec::new();
        let validator = Validator::new(dao, rules);
        let result = validator.detect_m3_cycle();
        assert!(
            result.is_err(),
            "Le cycle M3_DRIVER <-> M3_TREE doit être détecté"
        );
        let err = result.unwrap_err();
        assert!(
            err.contains("Cycle M3 détecté"),
            "Le message doit indiquer un cycle M3, got: {}",
            err
        );
        assert!(
            err.contains("M3_DRIVER") && err.contains("M3_TREE"),
            "Le cycle doit impliquer M3_DRIVER et M3_TREE, got: {}",
            err
        );
    }

    #[test]
    fn test_m3_acyclic_when_no_cycle() {
        let mut dao = build_test_dao();
        // Casser tous les cycles : M3_TREE ne dépend plus de M3_DRIVER,
        // et M3_BRANCH n'a plus de dépendance (graphe acyclique)
        dao.conn_mut()
            .execute(
                "UPDATE m3_primitives SET dependencies = ?1 WHERE id = ?2",
                rusqlite::params![Some(r#"["M3_BRANCH"]"#), "M3_TREE"],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "UPDATE m3_primitives SET dependencies = ?1 WHERE id = ?2",
                rusqlite::params![Some(r#"[]"#), "M3_BRANCH"],
            )
            .unwrap();
        let rules: Vec<crate::dao::Rule> = Vec::new();
        let validator = Validator::new(dao, rules);
        let result = validator.detect_m3_cycle();
        assert!(result.is_ok(), "Graphe acyclique doit retourner Ok, got: {:?}", result.err());
    }
}
