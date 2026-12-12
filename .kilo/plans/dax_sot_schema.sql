-- Schéma SQLite pour la SOT DAX (dax_sot.db)
-- Source of Truth unique pour citizens, skills, règles invariantes et ADR
-- Remplace le parsing répétitif de YAML/MD à chaque requête

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ============================================================
-- Table citizens : citoyens ENV2
-- ============================================================
CREATE TABLE IF NOT EXISTS citizens (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    stratum TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    path TEXT NOT NULL,
    entry_point TEXT,
    intent_hash TEXT,
    wal_ref TEXT,
    created TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    rules_ref TEXT  -- JSON array d'IDs de règles (ex: ["RULE-CDP-001", "RULE-AUTH-002"])
);

-- ============================================================
-- Table skills : skills citoyens
-- ============================================================
CREATE TABLE IF NOT EXISTS skills (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    citizen_id TEXT,  -- NULL si le skill n'est pas lié à un citizen spécifique
    capabilities TEXT NOT NULL,       -- JSON array sérialisé
    invoke_when TEXT NOT NULL,        -- JSON array sérialisé
    dependencies TEXT NOT NULL,       -- JSON array sérialisé
    path TEXT NOT NULL,
    version TEXT NOT NULL DEFAULT '1.0.0',
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Table rules : Registre des invariants
-- ============================================================
CREATE TABLE IF NOT EXISTS rules (
    rule_id TEXT PRIMARY KEY,      -- ex: RULE-CDP-001, RULE-M3-BRANCH-001
    description TEXT NOT NULL,
    source_file TEXT,
    severity TEXT NOT NULL DEFAULT 'medium',
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Table adr : Architecture Decision Records
-- ============================================================
CREATE TABLE IF NOT EXISTS adr (
    adr_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'proposed',
    intent_hash TEXT,
    repository TEXT,
    path TEXT,
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Table sync_log : Traçabilité des modifications
-- ============================================================
CREATE TABLE IF NOT EXISTS sync_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    action TEXT NOT NULL,       -- INSERT, UPDATE, DELETE
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Table m3_primitives : Primitives M3 (driver, loop, branch, tree, synapse)
-- ============================================================
CREATE TABLE IF NOT EXISTS m3_primitives (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,          -- 'driver', 'loop', 'branch', 'tree', 'synapse'
    description TEXT,
    capabilities TEXT,           -- JSON array sérialisé
    invoke_when TEXT,            -- JSON array sérialisé
    dependencies TEXT,           -- JSON array sérialisé
    path TEXT,
    version TEXT NOT NULL DEFAULT '1.0.0',
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Table m3_branch_mapping : Mapping target_id CDP ↔ branche M3
-- ============================================================
CREATE TABLE IF NOT EXISTS m3_branch_mapping (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_id TEXT NOT NULL,     -- target_id CDP
    branch_id TEXT NOT NULL,     -- branche M3 associée
    mapping_type TEXT NOT NULL,  -- 'cdp_to_branch', 'branch_to_cdp'
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'active'
);

-- ============================================================
-- Table m3_loop_session : Sessions de boucle M3
-- ============================================================
CREATE TABLE IF NOT EXISTS m3_loop_session (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    loop_type TEXT NOT NULL,     -- 'boot', 'closeout', 'wal_append'
    status TEXT NOT NULL DEFAULT 'open',  -- 'open', 'closed'
    started_at TEXT DEFAULT CURRENT_TIMESTAMP,
    closed_at TEXT,
    proof_hash TEXT
);

-- ============================================================
-- Index pour performance des requêtes
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_citizens_stratum ON citizens(stratum);
CREATE INDEX IF NOT EXISTS idx_citizens_status ON citizens(status);
CREATE INDEX IF NOT EXISTS idx_skills_citizen_id ON skills(citizen_id);
CREATE INDEX IF NOT EXISTS idx_skills_id ON skills(id);
CREATE INDEX IF NOT EXISTS idx_rules_rule_id ON rules(rule_id);
CREATE INDEX IF NOT EXISTS idx_adr_status ON adr(status);
CREATE INDEX IF NOT EXISTS idx_sync_log_table ON sync_log(table_name);
CREATE INDEX IF NOT EXISTS idx_sync_log_timestamp ON sync_log(timestamp);
CREATE INDEX IF NOT EXISTS idx_m3_primitives_type ON m3_primitives(type);
CREATE INDEX IF NOT EXISTS idx_m3_branch_mapping_target ON m3_branch_mapping(target_id);
CREATE INDEX IF NOT EXISTS idx_m3_branch_mapping_branch ON m3_branch_mapping(branch_id);
CREATE INDEX IF NOT EXISTS idx_m3_loop_session_id ON m3_loop_session(session_id);

-- ============================================================
-- Vue : citoyens avec leurs skills associés
-- ============================================================
CREATE VIEW IF NOT EXISTS citizen_skills_view AS
SELECT c.id, c.name, c.role, c.stratum, c.status, c.path,
       s.id as skill_id, s.name as skill_name, s.capabilities, s.invoke_when, s.dependencies
FROM citizens c
LEFT JOIN skills s ON s.citizen_id = c.id;

-- ============================================================
-- Vue : règles par citoyen (via rules_ref)
-- ============================================================
CREATE VIEW IF NOT EXISTS citizen_rules_view AS
SELECT c.id as citizen_id, c.name as citizen_name, r.rule_id, r.description, r.severity
FROM citizens c, rules r
WHERE c.rules_ref IS NOT NULL
  AND json_extract(c.rules_ref, '$[0]') IS NOT NULL;

-- ============================================================
-- Données initiales : Règles invariantes (registre des invariants)
-- 8 règles existantes + 4 nouvelles règles M3
-- ============================================================
INSERT OR IGNORE INTO rules (rule_id, description, source_file, severity) VALUES
('RULE-CDP-001', 'Toute opération CDP agentique sur le Profil 2 uniquement (port 9222)', 'ADR-2026-12-07-001-CHROMIUM-PROFILE2-AGENTIQUE.md', 'critical'),
('RULE-AUTH-002', 'Interdiction d''utiliser des profils Chromium temporaires ou headless', 'chromium-runtime-invariants.md', 'critical'),
('RULE-GOV-003', 'Préfixe de commit [GOV] obligatoire pour toute modification de gouvernance', 'ADR-CLINE-DEV-AUTONOMY.md', 'high'),
('RULE-NOFORCE-004', 'Interdiction de git push --force sans vérification des étapes 1-3', 'git-remote-safety.md', 'high'),
('RULE-NOBINARY-005', 'Interdiction de commiter des binaires (*.snapshot, *.pkl, *.db)', 'ADR-CLINE-DEV-AUTONOMY.md', 'medium'),
('RULE-SWARM-006', 'Vérification SWARM (swarm_check.py --reserve) avant toute action sur un repo', 'ADR-CLINE-DEV-AUTONOMY.md', 'high'),
('RULE-NOHEADLESS-007', 'Interdiction de --headless sauf ordre explicite écrit de l''utilisateur', 'chromium-runtime-invariants.md', 'critical'),
('RULE-PATH-008', 'Explicit Path Compliance : utiliser le chemin utilisateur tel quel', 'explicit-path-compliance.md', 'medium'),
-- Nouvelles règles M3
('RULE-M3-BRANCH-001', 'Vérifier que toute opération d''écriture a un mapping branche M3 valide', 'M3_BRANCH_DRIVER', 'critical'),
('RULE-M3-LOOP-002', 'Vérifier que chaque session de boucle M3 est fermée proprement (kilo.session.close)', 'M3_LOOP_DRIVER', 'high'),
('RULE-M3-SYNAPSE-003', 'Vérifier que les preuves sont propagées via WAZAA avant fermeture de session', 'M3_SYNAPSE_DRIVER', 'high'),
('RULE-M3-TREE-004', 'Vérifier l''acyclicité du sous-graphe M3 causé par les opérations CDP', 'M3_TREE_DRIVER', 'medium');

-- ============================================================
-- Données initiales : Primitives M3
-- ============================================================
INSERT OR IGNORE INTO m3_primitives (id, name, type, description, capabilities, invoke_when, dependencies, path, version) VALUES
('M3_DRIVER', 'M3 Driver', 'driver', 'Pilote les topologies M3, résolve les cibles CDP, exécution d''étapes CDP', '["resolve_target", "cdp_attach", "cdp_execute_step", "wal_seal", "m3_branch_mapping"]', '["m3driver_cdp", "m3tree_attach", "cdp_procedural_step", "wal_seal_cdp"]', '["M3TREE", "M3SYNAPSE", "browser-conductor"]', 'citizens/m3-driver/', '1.0.0'),
('M3_LOOP', 'M3 Loop', 'loop', 'Boucles de feedback M3, gestion des cycles d''autopoïèse', '["session_boot", "session_closeout", "wal_append", "loop_repair"]', '["loop_session_boot_run", "loop_session_closeout_run", "loop_kiva_wal_append"]', '["M3_DRIVER", "M3_SYNAPSE", "WAZAA"]', 'citizens/m3-loop/', '1.0.0'),
('M3_BRANCH', 'M3 Branch', 'branch', 'Mapping branches M3 ↔ git, gestion des worktrees M3', '["m3_attach", "m3_detach", "branch_sync", "branch_validate"]', '["m3_branch_attach", "m3_branch_detach", "branch_sync_request"]', '["M3_DRIVER", "git-hook-manager", "shard-manager"]', 'citizens/m3-branch/', '1.0.0'),
('M3_TREE', 'M3 Tree', 'tree', 'Gestion de l''arbre M3, invariants de structure, détection de cycles', '["acyclic_check", "cycle_detection", "structure_validate", "tree_walk"]', '["m3_tree_validate", "m3_tree_cycle_check", "m3_tree_walk"]', '["M3_DRIVER", "M3_BRANCH"]', 'citizens/m3-tree/', '1.0.0'),
('M3_SYNAPSE', 'M3 Synapse', 'synapse', 'Communication inter-nœuds M3, propagation des preuves', '["propagate_proof", "sync_wal", "broadcast_event", "synapse_health"]', '["m3_synapse_propagate", "m3_synapse_sync", "m3_synapse_broadcast"]', '["M3_DRIVER", "WAZAA", "HERMES"]', 'citizens/m3-synapse/', '1.0.0'),
('CDP_SESSION_MANAGER', 'CDP Session Manager', 'driver', 'Orchestration CDP Profil 2 (9222), gestion des sessions Chromium', '["cdp_send", "cdp_read", "dom_proof", "m3_branch_mapping", "memory_pole_write", "browser_session_discovery"]', '["cdp_send", "chromium_profile2", "gemini_cdp", "m3_cdp", "cdp_memory_trace"]', '["browser-conductor", "citizen-m3driver", "Mnemo", "MIMIR", "HERMES"]', 'citizens/cdp-session-manager/', '1.0.0');
