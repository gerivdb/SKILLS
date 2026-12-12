// src/dao.rs — Accès à la base DAX SQLite
// Lit les tables citizens, m3_branches, m3tree_nodes, proofs, etc. depuis skills_database.db

use rusqlite::{Connection, Row};
use serde::Serialize;
use std::collections::HashMap;
use std::path::Path;

/// Représente un citizen de la SOT DAX (schéma réel : name, command, working_dir, ...)
#[derive(Debug, Clone, Serialize)]
pub struct Citizen {
    pub id: String,
    pub name: String,
    pub command: Option<String>,
    pub working_dir: Option<String>,
    pub auto_start: Option<i32>,
    pub restart_policy: Option<String>,
    pub lock_file: Option<String>,
    pub log_file: Option<String>,
    pub status: Option<String>,
    pub vex_resident: Option<i32>,
    pub vex_config_json: Option<String>,
    pub rules_ref: Option<String>,
}

/// Représente une branche M3
#[derive(Debug, Clone, Serialize)]
pub struct M3Branch {
    pub branch_id: String,
    pub tree_id: Option<String>,
    pub branch_type: Option<String>,
    pub created_utc: Option<String>,
    pub merged_utc: Option<String>,
    pub merged_into: Option<String>,
}

/// Représente un node M3Tree
#[derive(Debug, Clone, Serialize)]
pub struct M3TreeNode {
    pub node_id: String,
    pub node_type: Option<String>,
    pub stratum: Option<String>,
    pub status: Option<String>,
    pub parent_node_id: Option<String>,
    pub resource_type: Option<String>,
    pub wal_hash: Option<String>,
}

/// Représente une preuve DAX
#[derive(Debug, Clone, Serialize)]
pub struct Proof {
    pub id: Option<i32>,
    pub action: Option<String>,
    pub entity_name: Option<String>,
    pub hash_sha256: Option<String>,
    pub timestamp_utc: Option<String>,
    pub exit_code: Option<i32>,
    pub target_id: Option<String>,
    pub skill: Option<String>,
    pub citizen: Option<String>,
    pub url_fragment: Option<String>,
}

/// Résultat générique d'une requête DAX (table arbitraire)
#[derive(Debug, Clone, Serialize)]
pub struct DaxQueryResult {
    pub found: bool,
    pub row: Option<HashMap<String, serde_json::Value>>,
}

/// DAO pour accéder à la base DAX SQLite
pub struct Dao {
    conn: Connection,
}

impl Dao {
    pub fn conn_mut(&mut self) -> &mut Connection {
        &mut self.conn
    }

    /// Crée un Dao sur une base SQLite en mémoire (utile pour les tests).
    pub fn new_in_memory() -> rusqlite::Result<Self> {
        let conn = Connection::open_in_memory()?;
        Ok(Dao { conn })
    }

    pub fn new(db_path: &Path) -> rusqlite::Result<Self> {
        let conn = Connection::open_with_flags(db_path, rusqlite::OpenFlags::SQLITE_OPEN_READ_ONLY)?;
        Ok(Dao { conn })
    }

    /// Récupère tous les citizens
    pub fn get_all_citizens(&self) -> rusqlite::Result<Vec<Citizen>> {
        let mut stmt = self.conn.prepare(
            "SELECT name, command, working_dir, auto_start, restart_policy, lock_file, log_file, status, vex_resident, vex_config_json FROM citizens ORDER BY name"
        )?;
        let citizens = stmt.query_map([], |row| {
            Ok(Citizen {
                id: row.get::<_, String>(0)?.clone(),
                name: row.get(0)?,
                command: row.get(1)?,
                working_dir: row.get(2)?,
                auto_start: row.get(3)?,
                restart_policy: row.get(4)?,
                lock_file: row.get(5)?,
                log_file: row.get(6)?,
                status: row.get(7)?,
                vex_resident: row.get(8)?,
                vex_config_json: row.get(9)?,
                rules_ref: None,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(citizens)
    }

    /// Récupère un citizen par son nom (id dans le modèle logique)
    pub fn get_citizen(&self, id: &str) -> rusqlite::Result<Option<Citizen>> {
        let mut stmt = self.conn.prepare(
            "SELECT name, command, working_dir, auto_start, restart_policy, lock_file, log_file, status, vex_resident, vex_config_json FROM citizens WHERE name = ?1"
        )?;
        let mut rows = stmt.query_map([id], |row| {
            Ok(Citizen {
                id: row.get::<_, String>(0)?.clone(),
                name: row.get(0)?,
                command: row.get(1)?,
                working_dir: row.get(2)?,
                auto_start: row.get(3)?,
                restart_policy: row.get(4)?,
                lock_file: row.get(5)?,
                log_file: row.get(6)?,
                status: row.get(7)?,
                vex_resident: row.get(8)?,
                vex_config_json: row.get(9)?,
                rules_ref: None,
            })
        })?;
        match rows.next() {
            Some(Ok(c)) => Ok(Some(c)),
            None => Ok(None),
            Some(Err(e)) => Err(e),
        }
    }

    /// Récupère toutes les branches M3
    pub fn get_all_m3_branches(&self) -> rusqlite::Result<Vec<M3Branch>> {
        let mut stmt = self.conn.prepare(
            "SELECT branch_id, tree_id, branch_type, created_utc, merged_utc, merged_into FROM m3_branches ORDER BY branch_id"
        )?;
        let branches = stmt.query_map([], |row| {
            Ok(M3Branch {
                branch_id: row.get(0)?,
                tree_id: row.get(1)?,
                branch_type: row.get(2)?,
                created_utc: row.get(3)?,
                merged_utc: row.get(4)?,
                merged_into: row.get(5)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(branches)
    }

    /// Récupère tous les nodes M3Tree
    pub fn get_all_m3tree_nodes(&self) -> rusqlite::Result<Vec<M3TreeNode>> {
        let mut stmt = self.conn.prepare(
            "SELECT node_id, node_type, stratum, status, parent_node_id, resource_type, wal_hash FROM m3tree_nodes ORDER BY node_id"
        )?;
        let nodes = stmt.query_map([], |row| {
            Ok(M3TreeNode {
                node_id: row.get(0)?,
                node_type: row.get(1)?,
                stratum: row.get(2)?,
                status: row.get(3)?,
                parent_node_id: row.get(4)?,
                resource_type: row.get(5)?,
                wal_hash: row.get(6)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(nodes)
    }

    /// Récupère toutes les preuves
    pub fn get_all_proofs(&self) -> rusqlite::Result<Vec<Proof>> {
        let mut stmt = self.conn.prepare(
            "SELECT id, action, entity_name, hash_sha256, timestamp_utc, exit_code, targetId, skill, citizen, url_fragment FROM proofs ORDER BY id DESC LIMIT 100"
        )?;
        let proofs = stmt.query_map([], |row| {
            Ok(Proof {
                id: row.get(0)?,
                action: row.get(1)?,
                entity_name: row.get(2)?,
                hash_sha256: row.get(3)?,
                timestamp_utc: row.get(4)?,
                exit_code: row.get(5)?,
                target_id: row.get(6)?,
                skill: row.get(7)?,
                citizen: row.get(8)?,
                url_fragment: row.get(9)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(proofs)
    }

    /// Requête générique DAX : retourne la première ligne d'une table par ID.
    /// table : nom de la table
    /// id_col : nom de la colonne ID
    /// id_val : valeur de l'ID à rechercher
    pub fn dax_query(&self, table: &str, id_col: &str, id_val: &str) -> rusqlite::Result<DaxQueryResult> {
        // Vérifier que la table existe (protection contre l'injection SQL basique)
        let valid_tables: Vec<&str> = vec![
            "citizens", "m3_branches", "m3tree_nodes", "proofs", "repos",
            "mcp_servers", "extensions_m3", "strates", "specifications",
            "m3_synapses", "git_commits", "errors", "wal_entries"
        ];
        if !valid_tables.contains(&table) {
            return Ok(DaxQueryResult { found: false, row: None });
        }

        let mut stmt = self.conn.prepare(&format!(
            "SELECT * FROM {} WHERE {} = ?1 LIMIT 1", table, id_col
        ))?;

        let col_count = stmt.column_count();
        let col_names: Vec<String> = (0..col_count)
            .map(|i| stmt.column_name(i).unwrap_or("").to_string())
            .collect();

        let mut rows = stmt.query_map([id_val], |row: &Row<'_>| {
            let mut map = HashMap::new();
            for (i, col_name) in col_names.iter().enumerate() {
                let val: rusqlite::types::Value = row.get_ref(i)?.into();
                let json_val = match val {
                    rusqlite::types::Value::Null => serde_json::Value::Null,
                    rusqlite::types::Value::Integer(v) => serde_json::json!(v),
                    rusqlite::types::Value::Real(v) => serde_json::json!(v),
                    rusqlite::types::Value::Text(v) => serde_json::json!(v),
                    rusqlite::types::Value::Blob(_) => serde_json::Value::Null,
                };
                map.insert(col_name.clone(), json_val);
            }
            Ok(map)
        })?;

        match rows.next() {
            Some(Ok(row)) => Ok(DaxQueryResult { found: true, row: Some(row) }),
            None => Ok(DaxQueryResult { found: false, row: None }),
            Some(Err(e)) => Err(e),
        }
    }

    /// Requête DAX simplifiée : table + id (colonne par défaut "name" ou "id" selon la table).
    pub fn dax_query_by_id(&self, table: &str, id_val: &str) -> rusqlite::Result<DaxQueryResult> {
        let id_col = match table {
            "citizens" => "name",
            "m3_branches" => "branch_id",
            "m3tree_nodes" => "node_id",
            "proofs" => "id",
            "repos" => "name",
            "mcp_servers" => "server_name",
            "extensions_m3" => "id",
            "strates" => "name",
            "specifications" => "id",
            "m3_synapses" => "id",
            "git_commits" => "sha",
            "errors" => "id",
            "wal_entries" => "entry_id",
            _ => "id",
        };
        self.dax_query(table, id_col, id_val)
    }
}
