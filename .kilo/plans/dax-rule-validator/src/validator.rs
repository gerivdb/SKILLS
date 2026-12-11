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
                        citizen_id: None,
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
                        citizen_id: None,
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
                        citizen_id: None,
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
                        citizen_id: None,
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
                        citizen_id: None,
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
}
