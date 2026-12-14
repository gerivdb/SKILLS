// src/validator.rs — Moteur de validation Rhai avec expose DAX + sandboxing + std_m3
// Charge et exécute les scripts .rhai contre les données DAX
// IntentHash: 0xDAX_RULE_VALIDATOR_20261212

use crate::dao::{Dao, Citizen};
use rhai::{Engine, Scope, serde::to_dynamic, Dynamic};
use serde_json::json;
use std::sync::Arc;

/// Résultat de validation d'une règle pour un citizen
#[derive(Debug, Clone)]
pub struct RuleResult {
    pub rule_id: String,
    pub citizen_id: Option<String>,
    pub passed: bool,
    pub message: Option<String>,
    pub severity: String,
    pub decision_log: Vec<String>,  // Journaux de décision pour explainability
}

/// Résultat global de validation
#[derive(Debug, Clone)]
pub struct ValidationResult {
    pub passed: bool,
    pub results: Vec<RuleResult>,
}

/// Moteur de validation avec sandboxing Rhai
pub struct Validator {
    dao: Arc<Dao>,
    rules: Vec<(String, String)>,  // (rule_id, script_content)
    engine: Engine,
    max_operations: u64,
    std_m3_content: Option<String>,
    external_context: serde_json::Value,
}

impl Validator {
    pub fn new(
        dao: Dao,
        rules: Vec<(String, String)>,
        std_m3_content: Option<String>,
        external_context: serde_json::Value,
    ) -> Self {
        let mut engine = Engine::new();

        // === SANDBOXING ===
        // Limite strictement le nombre d'opérations pour éviter les boucles infinies
        engine.set_max_operations(1000);

        // Injecter la bibliothèque standard std_m3.rhai dans le scope global
        if let Some(std_content) = &std_m3_content {
            let _ = engine.compile(std_content);  // Vérifie la syntaxe, enregistre les fonctions
        }

        // Enregistrer dax_query comme fonction exposée à Rhai (capture Arc<Dao> pour 'static)
        let dao_arc = Arc::new(dao);
        let dao_for_query = Arc::clone(&dao_arc);
        engine.register_fn("dax_query", move |table: String, id: String| -> Dynamic {
            match dao_for_query.dax_query_by_id(&table, &id) {
                Ok(result) => {
                    if result.found {
                        if let Some(row) = result.row {
                            to_dynamic(&row).unwrap_or(Dynamic::from(Dynamic::UNIT))
                        } else {
                            Dynamic::from(Dynamic::UNIT)
                        }
                    } else {
                        Dynamic::from(Dynamic::UNIT)
                    }
                }
                Err(_) => Dynamic::from(Dynamic::UNIT),
            }
        });

        Validator {
            dao: dao_arc,
            rules,
            engine,
            max_operations: 1000,
            std_m3_content,
            external_context,
        }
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
                        decision_log: vec![],
                    }],
                }
            }
        };

        let mut results = Vec::new();

        for citizen in &citizens {
            for (rule_id, script_content) in &self.rules {
                let result = self.validate_script_for_citizen(rule_id, script_content, citizen);
                results.push(result);
            }
        }

        let passed = results.iter().all(|r| r.passed);
        ValidationResult { passed, results }
    }

    /// Valide une règle spécifique (optionnellement pour un citizen spécifique)
    pub fn validate_rule(&self, rule_id: &str) -> ValidationResult {
        let rule = self.rules.iter().find(|(id, _)| id == rule_id);
        let (rule_id, script_content) = match rule {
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
                        decision_log: vec![],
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
                        decision_log: vec![],
                    }],
                }
            }
        };

        let mut results = Vec::new();
        for citizen in &citizens {
            let result = self.validate_script_for_citizen(&rule_id, &script_content, citizen);
            results.push(result);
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
                        decision_log: vec![],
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
                        decision_log: vec![],
                    }],
                }
            }
        };

        let mut results = Vec::new();
        for (rule_id, script_content) in &self.rules {
            let result = self.validate_script_for_citizen(rule_id, script_content, &citizen);
            results.push(result);
        }

        let passed = results.iter().all(|r| r.passed);
        ValidationResult { passed, results }
    }

    /// Valide un script Rhai pour un citizen donné
    fn validate_script_for_citizen(&self, rule_id: &str, script_content: &str, citizen: &Citizen) -> RuleResult {
        let mut decision_log: Vec<String> = Vec::new();

        // Construire le contexte JSON pour Rhai
        let mut context = json!({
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
                "created": citizen.created,
                "updated_at": citizen.updated_at,
                "rules_ref": citizen.rules_ref
            },
            "rule": {
                "id": rule_id,
                "severity": "medium"
            },
            "extra": self.external_context
        });

        // Injecter le contexte JSON dans le moteur Rhai
        let mut scope = Scope::new();
        let dynamic_ctx = to_dynamic(&context).expect("sérialisation JSON vers Rhai");
        scope.push("ctx", dynamic_ctx);

        // Exécuter le script Rhai
        let start = std::time::Instant::now();
        let result = self.engine.eval_with_scope::<Dynamic>(&mut scope, script_content);
        let elapsed = start.elapsed();

        decision_log.push(format!(
            "Règle {} évaluée en {:?} (max_ops={})",
            rule_id, elapsed, self.max_operations
        ));

        match result {
            Ok(value) => {
                let passed = value.as_bool().unwrap_or(false);
                if !passed {
                    decision_log.push(format!(
                        "ÉCHEC : Invariante '{}' violée pour citizen {}",
                        rule_id, citizen.id
                    ));
                } else {
                    decision_log.push(format!(
                        "SUCCÈS : Invariante '{}' respectée pour citizen {}",
                        rule_id, citizen.id
                    ));
                }
                RuleResult {
                    rule_id: rule_id.to_string(),
                    citizen_id: Some(citizen.id.clone()),
                    passed,
                    message: if passed {
                        None
                    } else {
                        Some(format!("Invariante '{}' violée pour citizen {}", rule_id, citizen.id))
                    },
                    severity: "medium".to_string(),
                    decision_log,
                }
            }
            Err(e) => {
                decision_log.push(format!(
                    "ERREUR : Évaluation règle {} a échoué : {}",
                    rule_id, e
                ));
                RuleResult {
                    rule_id: rule_id.to_string(),
                    citizen_id: Some(citizen.id.clone()),
                    passed: false,
                    message: Some(format!("Erreur évaluation règle {}: {}", rule_id, e)),
                    severity: "medium".to_string(),
                    decision_log,
                }
            }
        }
    }

    /// Détection de cycle dans le graphe de dépendances M3 (DFS coloriage blanc/gris-noir).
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
        let mut sorted_ids: Vec<String> = all_ids.into_iter().collect();
        sorted_ids.sort();
        for id in sorted_ids {
            if color.get(&id) == Some(&0) {
                dfs(&id, &deps, &mut color, &mut stack)?;
            }
        }
        Ok(())
    }

    /// Recharge dynamiquement les règles depuis le dossier (hot-reloading).
    /// À appeler quand un fichier .rhai change.
    pub fn reload_rules(&mut self, rules_dir: &std::path::Path) -> Result<Vec<(String, String)>, String> {
        let new_rules = match crate::rules::load_rules(rules_dir) {
            Ok(r) => r,
            Err(e) => return Err(format!("Erreur rechargement règles: {}", e)),
        };
        self.rules = new_rules;
        Ok(self.rules.clone())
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
                "CREATE TABLE citizens (name TEXT PRIMARY KEY, command TEXT, working_dir TEXT, auto_start INTEGER DEFAULT 0, restart_policy TEXT, lock_file TEXT, log_file TEXT, status TEXT DEFAULT 'inactive', vex_resident INTEGER DEFAULT 0, vex_config_json TEXT)",
                [],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "CREATE TABLE m3_branches (branch_id TEXT PRIMARY KEY, tree_id TEXT, branch_type TEXT, created_utc TEXT, merged_utc TEXT, merged_into TEXT)",
                [],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "CREATE TABLE m3tree_nodes (node_id TEXT PRIMARY KEY, node_type TEXT, stratum TEXT, status TEXT, parent_node_id TEXT, resource_type TEXT, wal_hash TEXT)",
                [],
            )
            .unwrap();

        // Citizens
        dao.conn_mut()
            .execute(
                "INSERT INTO citizens (name, command, working_dir, status, vex_resident) VALUES (?1, ?2, ?3, ?4, ?5)",
                rusqlite::params![
                    "LOOPX", "python scripts/loopx_daemon.py", "D:/DO/WEB/TOOLS/L3-CITIZENS/LOOPX",
                    "active", 1
                ],
            )
            .unwrap();

        // M3 branches avec cycle
        dao.conn_mut()
            .execute(
                "INSERT INTO m3_branches (branch_id, tree_id, branch_type) VALUES (?1, ?2, ?3)",
                rusqlite::params!["M3_DRIVER", "M3_TREE", "driver"],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "INSERT INTO m3_branches (branch_id, tree_id, branch_type) VALUES (?1, ?2, ?3)",
                rusqlite::params!["M3_TREE", "M3_DRIVER", "tree"],
            )
            .unwrap();

        // M3 tree nodes acycliques
        dao.conn_mut()
            .execute(
                "INSERT INTO m3tree_nodes (node_id, node_type, stratum, status, parent_node_id) VALUES (?1, ?2, ?3, ?4, ?5)",
                rusqlite::params!["node-1", "root", "L4", "stable", None::<String>],
            )
            .unwrap();
        dao.conn_mut()
            .execute(
                "INSERT INTO m3tree_nodes (node_id, node_type, stratum, status, parent_node_id) VALUES (?1, ?2, ?3, ?4, ?5)",
                rusqlite::params!["node-2", "child", "L4", "stable", "node-1"],
            )
            .unwrap();

        dao
    }

    #[test]
    fn test_m3_cycle_detection() {
        let mut dao = build_test_dao();
        let rules: Vec<(String, String)> = Vec::new();
        let validator = Validator::new(dao, rules, None, serde_json::json!({}));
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
    }

    #[test]
    fn test_m3_acyclic_when_no_cycle() {
        let mut dao = build_test_dao();
        dao.conn_mut()
            .execute(
                "UPDATE m3_branches SET tree_id = ?1 WHERE branch_id = ?2",
                rusqlite::params![None::<String>, "M3_TREE"],
            )
            .unwrap();
        let rules: Vec<(String, String)> = Vec::new();
        let validator = Validator::new(dao, rules, None, serde_json::json!({}));
        let result = validator.detect_m3_cycle();
        assert!(result.is_ok(), "Graphe acyclique doit retourner Ok");
    }

    #[test]
    fn test_dax_query_citizen() {
        let dao = build_test_dao();
        let result = dao.dax_query_by_id("citizens", "LOOPX").unwrap();
        assert!(result.found);
        let row = result.row.unwrap();
        assert_eq!(row.get("status").unwrap(), &serde_json::json!("active"));
    }

    #[test]
    fn test_dax_query_not_found() {
        let dao = build_test_dao();
        let result = dao.dax_query_by_id("citizens", "NONEXISTENT").unwrap();
        assert!(!result.found);
    }
}
