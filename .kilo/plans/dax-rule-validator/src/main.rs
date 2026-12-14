// src/main.rs — Point d'entrée du DAX-RULE-Validator
// Lit la base DAX SQLite, vérifie les invariants via Rhai, retourne code 0 ou 1.
// IntentHash: 0xDAX_RULE_VALIDATOR_MAIN_20261212

use std::process::exit;
use std::path::PathBuf;

use clap::Parser;

mod dao;
mod reporter;
mod rules;
mod validator;

#[derive(Parser, Debug)]
#[command(author, version, about = "DAX-RULE-Validator — Validateur d'invariants pour SOT DAX (ENV2)")]
struct Args {
    /// Chemin vers la base DAX SQLite
    #[arg(short = 'd', long = "db", default_value = "skills_database.db")]
    db_path: PathBuf,

    /// Valider un citizen spécifique (id)
    #[arg(short = 'c', long = "citizen")]
    citizen_id: Option<String>,

    /// Valider une règle spécifique (id)
    #[arg(short = 'r', long = "rule")]
    rule_id: Option<String>,

    /// Format de sortie (text ou json)
    #[arg(short = 'f', long = "format", default_value = "text")]
    format: String,

    /// Fichier de sortie pour le rapport (optionnel)
    #[arg(short = 'o', long = "output")]
    output: Option<PathBuf>,

    /// Répertoire contenant les règles Rhai
    #[arg(long = "rules-dir", default_value = "src/rules")]
    rules_dir: PathBuf,

    /// Activer le mode verbeux
    #[arg(short = 'v', long = "verbose")]
    verbose: bool,

    /// Contexte JSON externe injecté dans le scope Rhai (ctx.extra)
    #[arg(long = "context", default_value = "{}")]
    context: String,
}

fn main() {
    let args = Args::parse();

    if args.verbose {
        eprintln!("[DAX-RULE] Démarrage du validateur d'invariants");
        eprintln!("[DAX-RULE] Base DAX : {:?}", args.db_path);
        eprintln!("[DAX-RULE] Répertoire règles : {:?}", args.rules_dir);
    }

    // Vérifier que la base DAX existe
    if !args.db_path.exists() {
        eprintln!("[DAX-RULE] ERREUR : Base DAX introuvable : {:?}", args.db_path);
        exit(2);
    }

    // Charger les données depuis la base DAX
    let dao = match dao::Dao::new(&args.db_path) {
        Ok(d) => d,
        Err(e) => {
            eprintln!("[DAX-RULE] ERREUR : Impossible d'ouvrir la base DAX : {}", e);
            exit(2);
        }
    };

    // Charger les règles Rhai depuis le répertoire
    let rules = match rules::load_rules(&args.rules_dir) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("[DAX-RULE] ERREUR : Impossible de charger les règles Rhai : {}", e);
            exit(2);
        }
    };

    if args.verbose {
        eprintln!("[DAX-RULE] {} règles Rhai chargées", rules.len());
    }

    // Charger la bibliothèque standard std_m3.rhai
    let std_m3_content = match rules::load_std_m3(&args.rules_dir) {
        Ok(content) => {
            if args.verbose {
                eprintln!("[DAX-RULE] Bibliothèque standard std_m3.rhai chargée");
            }
            Some(content)
        }
        Err(e) => {
            eprintln!("[DAX-RULE] AVERTISSEMENT : std_m3.rhai non chargé : {}", e);
            None
        }
    };

    // Parser le contexte externe JSON
    let external_context: serde_json::Value = match serde_json::from_str(&args.context) {
        Ok(v) => v,
        Err(e) => {
            eprintln!("[DAX-RULE] ERREUR : Contexte JSON invalide : {}", e);
            exit(2);
        }
    };

    // Exécuter la validation
    let mut validator =
        validator::Validator::new(dao, rules, std_m3_content, external_context);
    let result = if let Some(citizen_id) = &args.citizen_id {
        validator.validate_citizen(citizen_id)
    } else if let Some(rule_id) = &args.rule_id {
        validator.validate_rule(rule_id)
    } else {
        validator.validate_all()
    };

    // Générer le rapport
    let report = reporter::Report::from_validation(&result, &args.format);

    // Écrire le rapport
    if let Some(output_path) = &args.output {
        if let Err(e) = std::fs::write(output_path, &report.content) {
            eprintln!("[DAX-RULE] ERREUR : Impossible d'écrire le rapport : {}", e);
            exit(2);
        }
    } else {
        print!("{}", report.content);
    }

    // Code de sortie
    if result.passed {
        if args.verbose {
            eprintln!("[DAX-RULE] Toutes les invariantes respectées — Code 0");
        }
        exit(0);
    } else {
        if args.verbose {
            eprintln!("[DAX-RULE] Invariantes violées — Code 1");
        }
        exit(1);
    }
}
