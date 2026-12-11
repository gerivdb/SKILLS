// src/dao.rs — Accès à la base DAX SQLite
// Lit les tables citizens, rules, skills depuis dax_sot.db

use rusqlite::Connection;
use serde::Serialize;
use std::path::Path;

/// Représente un citizen de la SOT DAX
#[derive(Debug, Clone, Serialize)]
pub struct Citizen {
    pub id: String,
    pub name: String,
    pub role: String,
    pub stratum: String,
    pub status: String,
    pub path: String,
    pub entry_point: Option<String>,
    pub intent_hash: Option<String>,
    pub wal_ref: Option<String>,
    pub created: Option<String>,
    pub updated_at: Option<String>,
    pub rules_ref: Option<String>, // JSON array d'IDs de règles
}

/// Représente une règle invariante de la SOT DAX
#[derive(Debug, Clone, Serialize)]
pub struct Rule {
    pub rule_id: String,
    pub description: String,
    pub source_file: Option<String>,
    pub severity: String,
    pub updated_at: Option<String>,
}

/// Représente un skill de la SOT DAX
#[derive(Debug, Clone, Serialize)]
pub struct Skill {
    pub id: String,
    pub name: String,
    pub citizen_id: Option<String>,
    pub capabilities: Option<String>,
    pub invoke_when: Option<String>,
    pub dependencies: Option<String>,
    pub path: String,
    pub version: Option<String>,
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
            "SELECT id, name, role, stratum, status, path, entry_point, intent_hash, wal_ref, created, updated_at, rules_ref FROM citizens ORDER BY id"
        )?;
        let citizens = stmt.query_map([], |row| {
            Ok(Citizen {
                id: row.get(0)?,
                name: row.get(1)?,
                role: row.get(2)?,
                stratum: row.get(3)?,
                status: row.get(4)?,
                path: row.get(5)?,
                entry_point: row.get(6)?,
                intent_hash: row.get(7)?,
                wal_ref: row.get(8)?,
                created: row.get(9)?,
                updated_at: row.get(10)?,
                rules_ref: row.get(11)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(citizens)
    }

    /// Récupère un citizen par son ID
    pub fn get_citizen(&self, id: &str) -> rusqlite::Result<Option<Citizen>> {
        let mut stmt = self.conn.prepare(
            "SELECT id, name, role, stratum, status, path, entry_point, intent_hash, wal_ref, created, updated_at, rules_ref FROM citizens WHERE id = ?1"
        )?;
        let mut rows = stmt.query_map([id], |row| {
            Ok(Citizen {
                id: row.get(0)?,
                name: row.get(1)?,
                role: row.get(2)?,
                stratum: row.get(3)?,
                status: row.get(4)?,
                path: row.get(5)?,
                entry_point: row.get(6)?,
                intent_hash: row.get(7)?,
                wal_ref: row.get(8)?,
                created: row.get(9)?,
                updated_at: row.get(10)?,
                rules_ref: row.get(11)?,
            })
        })?;
        match rows.next() {
            Some(Ok(c)) => Ok(Some(c)),
            Some(Ok(_none)) => Ok(None),
            Some(Err(e)) => Err(e),
            None => Ok(None),
        }
    }

    /// Récupère toutes les règles invariantes
    pub fn get_all_rules(&self) -> rusqlite::Result<Vec<Rule>> {
        let mut stmt = self.conn.prepare(
            "SELECT rule_id, description, source_file, severity, updated_at FROM rules ORDER BY rule_id"
        )?;
        let rules = stmt.query_map([], |row| {
            Ok(Rule {
                rule_id: row.get(0)?,
                description: row.get(1)?,
                source_file: row.get(2)?,
                severity: row.get(3)?,
                updated_at: row.get(4)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(rules)
    }

    /// Récupère une règle par son ID
    pub fn get_rule(&self, rule_id: &str) -> rusqlite::Result<Option<Rule>> {
        let mut stmt = self.conn.prepare(
            "SELECT rule_id, description, source_file, severity, updated_at FROM rules WHERE rule_id = ?1"
        )?;
        let mut rows = stmt.query_map([rule_id], |row| {
            Ok(Rule {
                rule_id: row.get(0)?,
                description: row.get(1)?,
                source_file: row.get(2)?,
                severity: row.get(3)?,
                updated_at: row.get(4)?,
            })
        })?;
        match rows.next() {
            Some(Ok(r)) => Ok(Some(r)),
            Some(Ok(_none)) => Ok(None),
            Some(Err(e)) => Err(e),
            None => Ok(None),
        }
    }

    /// Récupère tous les skills
    pub fn get_all_skills(&self) -> rusqlite::Result<Vec<Skill>> {
        let mut stmt = self.conn.prepare(
            "SELECT id, name, citizen_id, capabilities, invoke_when, dependencies, path, version FROM skills ORDER BY id"
        )?;
        let skills = stmt.query_map([], |row| {
            Ok(Skill {
                id: row.get(0)?,
                name: row.get(1)?,
                citizen_id: row.get(2)?,
                capabilities: row.get(3)?,
                invoke_when: row.get(4)?,
                dependencies: row.get(5)?,
                path: row.get(6)?,
                version: row.get(7)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(skills)
    }
}

/// Représente une primitive M3
#[derive(Debug, Clone, Serialize)]
pub struct M3Primitive {
    pub id: String,
    pub name: String,
    pub r#type: String,
    pub description: Option<String>,
    pub capabilities: Option<String>,
    pub invoke_when: Option<String>,
    pub dependencies: Option<String>,
    pub path: Option<String>,
    pub version: Option<String>,
}

impl Dao {
    /// Récupère toutes les primitives M3
    pub fn get_all_m3_primitives(&self) -> rusqlite::Result<Vec<M3Primitive>> {
        let mut stmt = self.conn.prepare(
            "SELECT id, name, type, description, capabilities, invoke_when, dependencies, path, version FROM m3_primitives ORDER BY id"
        )?;
        let primitives = stmt.query_map([], |row| {
            Ok(M3Primitive {
                id: row.get(0)?,
                name: row.get(1)?,
                r#type: row.get(2)?,
                description: row.get(3)?,
                capabilities: row.get(4)?,
                invoke_when: row.get(5)?,
                dependencies: row.get(6)?,
                path: row.get(7)?,
                version: row.get(8)?,
            })
        })?.collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(primitives)
    }
}
