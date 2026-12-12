// src/reporter.rs — Rapport détaillé des violations
// Génère un rapport texte ou JSON à partir du résultat de validation

use crate::validator::ValidationResult;

#[derive(Debug)]
pub struct Report {
    pub content: String,
}

impl Report {
    pub fn from_validation(result: &ValidationResult, format: &str) -> Self {
        let content = match format {
            "json" => Self::to_json(result),
            _ => Self::to_text(result),
        };
        Report { content }
    }

    fn to_text(result: &ValidationResult) -> String {
        let mut lines = Vec::new();

        lines.push("============================================================".to_string());
        lines.push("  DAX-RULE-Validator — Rapport de validation des invariants".to_string());
        lines.push("============================================================".to_string());
        lines.push("".to_string());

        if result.passed {
            lines.push("  STATUT : TOUTES LES INVARIANTES RESPECTÉES".to_string());
            lines.push("  Code de sortie : 0".to_string());
        } else {
            lines.push("  STATUT : INVARIANTES VIOLÉES".to_string());
            lines.push("  Code de sortie : 1".to_string());
        }

        lines.push("".to_string());
        lines.push(format!("  Nombre de vérifications : {}", result.results.len()).to_string());
        lines.push(format!("  Réussies : {}", result.results.iter().filter(|r| r.passed).count()).to_string());
        lines.push(format!("  Échouées : {}", result.results.iter().filter(|r| !r.passed).count()).to_string());
        lines.push("".to_string());

        for res in &result.results {
            lines.push(format!("  Règle : {}", res.rule_id).to_string());
            if let Some(cid) = &res.citizen_id {
                lines.push(format!("  Citizen : {}", cid).to_string());
            }
            lines.push(format!("  Sévérité : {}", res.severity).to_string());
            if res.passed {
                lines.push("  Statut : OK".to_string());
            } else {
                lines.push("  Statut : VIOLÉ".to_string());
                if let Some(msg) = &res.message {
                    lines.push(format!("  Détail : {}", msg).to_string());
                }
            }
            lines.push("".to_string());
        }

        lines.push("============================================================".to_string());
        lines.join("\n") + "\n"
    }

    fn to_json(result: &ValidationResult) -> String {
        use serde_json::json;

        let violations: Vec<serde_json::Value> = result.results
            .iter()
            .filter(|r| !r.passed)
            .map(|r| {
                json!({
                    "rule_id": r.rule_id,
                    "citizen_id": r.citizen_id,
                    "severity": r.severity,
                    "message": r.message
                })
            })
            .collect();

        let report = json!({
            "passed": result.passed,
            "total_checks": result.results.len(),
            "passed_checks": result.results.iter().filter(|r| r.passed).count(),
            "failed_checks": result.results.iter().filter(|r| !r.passed).count(),
            "violations": violations
        });

        serde_json::to_string_pretty(&report).unwrap_or_else(|e| format!("{{ \"error\": \"{} \" }}", e))
    }
}
