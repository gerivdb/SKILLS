#!/usr/bin/env python3
"""Création de la base DAX SOT avec toutes les tables M3 et les citoyens."""
import sqlite3, json, re, os
from pathlib import Path
from datetime import datetime, timezone

DB = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db")
SCHEMA = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot_schema.sql")
CITIZENS_DIR = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens")
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

if DB.exists():
    DB.unlink()

conn = sqlite3.connect(str(DB))
conn.execute("PRAGMA journal_mode = WAL")
conn.executescript(SCHEMA.read_text(encoding="utf-8"))

# ---------- Définition de tous les citoyens (existant + M3) ----------
all_citizens = {
    # Citizens existants (déjà sur le disque)
    'CLINE': ['RULE-CDP-001', 'RULE-AUTH-002', 'RULE-GOV-003'],
    'CLINE_CDP_NAVIGATOR': ['RULE-CDP-001', 'RULE-AUTH-002', 'RULE-NOHEADLESS-007'],
    'CLINE-DEV': ['RULE-CDP-001', 'RULE-GOV-003', 'RULE-NOFORCE-004', 'RULE-NOBINARY-005', 'RULE-SWARM-006'],
    'MERGE_KEEPER': ['RULE-GOV-003', 'RULE-NOFORCE-004', 'RULE-NOBINARY-005'],
    'SWARM_LEASE_MANAGER': ['RULE-SWARM-006'],
    'KIVA_CI_RUNNER': ['RULE-SWARM-006'],
    'MERGE_REVIEWER': ['RULE-GOV-003', 'RULE-NOFORCE-004'],
    'KILO_CONFIG_GUARDIAN': ['RULE-PATH-008'],
    'CITIZEN_AUDITOR': ['RULE-GOV-003', 'RULE-NOBINARY-005'],
    # Nouveaux citoyens M3
    'M3_DRIVER': ['RULE-M3-BRANCH-001', 'RULE-M3-TREE-004'],
    'M3_LOOP': ['RULE-M3-LOOP-002'],
    'M3_BRANCH': ['RULE-M3-BRANCH-001'],
    'M3_TREE': ['RULE-M3-TREE-004'],
    'M3_SYNAPSE': ['RULE-M3-SYNAPSE-003'],
    'CDP_SESSION_MANAGER': ['RULE-CDP-001', 'RULE-M3-LOOP-002'],
}

def parse_md(p):
    d = {}
    t = p.read_text(encoding="utf-8")
    for k, pat in {'id': r'^id:\s*(.+)$','name': r'^name:\s*(.+)$','role': r'^role:\s*(.+)$',
                   'stratum': r'^stratum:\s*(.+)$','status': r'^status:\s*(.+)$',
                   'path': r'^path:\s*(.+)$','entry_point': r'^entry_point:\s*(.+)$',
                   'intent_hash': r'^intent_hash:\s*(.+)$','created': r'^created:\s*(.+)$',
                   'wal_reference': r'^wal_reference:\s*(.+)$'}.items():
        m = re.search(pat, t, re.MULTILINE)
        if m: d[k] = m.group(1).strip()
    return d

for cid, rules in all_citizens.items():
    found = None
    # Essayer plusieurs noms de répertoires
    for cand in [cid.lower(), cid.lower().replace('_','-'), cid.lower().replace('-','_')]:
        d = CITIZENS_DIR / cand
        if d.exists() and (d / "CITIZEN.md").exists():
            found = d; break
    if not found:
        print(f"SKIP {cid}: répertoire introuvable (cherché: {cid.lower()}, {cid.lower().replace('_','-')}, {cid.lower().replace('-','_')})")
        continue
    data = parse_md(found / "CITIZEN.md")
    conn.execute("""INSERT INTO citizens VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (data.get('id',cid), data.get('name',cid), data.get('role',''),
         data.get('stratum','L3_EMERGENCE'), data.get('status','active'),
         data.get('path',f'citizens/{cid.lower()}/'), data.get('entry_point',''),
         data.get('intent_hash',''), data.get('wal_reference',''),
         data.get('created',now), now, json.dumps(rules)))

conn.commit()

# ---------- Skills ----------
all_skills = {
    'cline-citizen': ('CLINE', ['read', 'write', 'invoke'], ['generic'], []),
    'cline-citizen-cdp-navigator': ('CLINE_CDP_NAVIGATOR', ['cdp_send', 'cdp_read', 'dom_interpretation'], ['cdp_navigate', 'cdp_extract'], ['cdp-session-manager', 'browser-conductor']),
    'cline-dev-citizen': ('CLINE-DEV', ['write_code', 'run_kiva_ci', 'invoke_gateway', 'merge_prepare', 'shard_open', 'shard_close'], ['code_write', 'test_run', 'git_commit', 'shard_lifecycle'], ['swarm-leases', 'GATEWAY-MANAGER', 'KIVA-CLI', 'shard-manager', 'test-runner', 'git-commit', 'WAZAA']),
    'merge-keeper-citizen': ('MERGE_KEEPER', ['merge_validate', 'gov_prefix_check'], ['merge_request', 'diff_analysis_request'], ['KIVA-CLI', 'git-commit', 'git-hook-manager']),
    'swarm-lease-manager-citizen': ('SWARM_LEASE_MANAGER', ['lease_take', 'lease_release', 'lease_status', 'lease_renew'], ['swarm_lease_take', 'swarm_lease_release', 'swarm_lease_status', 'swarm_lease_renew'], ['SWARM', 'kilo.jsonc']),
    'kiva-ci-runner-citizen': ('KIVA_CI_RUNNER', ['run_kiva_ci', 'kiva_build', 'kiva_test', 'kiva_lint'], ['kiva_ci_request', 'kiva_build_request', 'kiva_test_request', 'kiva_lint_request'], ['KIVA-CLI', 'swarm-leases']),
    'merge-reviewer-citizen': ('MERGE_REVIEWER', ['code_review', 'merge_validate', 'diff_analysis', 'gov_prefix_check'], ['code_review_request', 'merge_request', 'diff_analysis_request'], ['MERGE_KEEPER', 'git-commit', 'git-hook-manager']),
    'kilo-config-guardian-citizen': ('KILO_CONFIG_GUARDIAN', ['config_validate', 'config_repair', 'schema_check', 'path_verify'], ['kilo_config_fix', 'schema_validation', 'path_verification'], ['kilo.jsonc', 'kilo.schema.json', 'validate_config_schema.ps1']),
    'citizen-auditor-citizen': ('CITIZEN_AUDITOR', ['audit_citizen', 'audit_rule', 'audit_skill'], ['citizen_audit_request', 'rule_audit_request', 'skill_audit_request'], ['CITIZENS.yaml', 'REGISTRY.yaml', 'GOVERNANCE-HUB']),
    'm3-driver-citizen': ('M3_DRIVER', ['resolve_target', 'cdp_attach', 'cdp_execute_step', 'wal_seal', 'm3_branch_mapping'], ['m3driver_cdp', 'm3tree_attach', 'cdp_procedural_step', 'wal_seal_cdp'], ['M3TREE', 'M3SYNAPSE', 'browser-conductor']),
    'm3-loop-citizen': ('M3_LOOP', ['session_boot', 'session_closeout', 'wal_append', 'loop_repair'], ['loop_session_boot_run', 'loop_session_closeout_run', 'loop_kiva_wal_append'], ['M3_DRIVER', 'M3_SYNAPSE', 'WAZAA']),
    'm3-branch-citizen': ('M3_BRANCH', ['m3_attach', 'm3_detach', 'branch_sync', 'branch_validate'], ['m3_branch_attach', 'm3_branch_detach', 'branch_sync_request'], ['M3_DRIVER', 'git-hook-manager', 'shard-manager']),
    'm3-tree-citizen': ('M3_TREE', ['acyclic_check', 'cycle_detection', 'structure_validate', 'tree_walk'], ['m3_tree_validate', 'm3_tree_cycle_check', 'm3_tree_walk'], ['M3_DRIVER', 'M3_BRANCH']),
    'm3-synapse-citizen': ('M3_SYNAPSE', ['propagate_proof', 'sync_wal', 'broadcast_event', 'synapse_health'], ['m3_synapse_propagate', 'm3_synapse_sync', 'm3_synapse_broadcast'], ['M3_DRIVER', 'WAZAA', 'HERMES']),
    'cdp-session-manager-citizen': ('CDP_SESSION_MANAGER', ['cdp_send', 'cdp_read', 'dom_proof', 'm3_branch_mapping', 'memory_pole_write', 'browser_session_discovery'], ['cdp_send', 'chromium_profile2', 'gemini_cdp', 'm3_cdp', 'cdp_memory_trace'], ['browser-conductor', 'citizen-m3driver', 'Mnemo', 'MIMIR', 'HERMES']),
    'clawx-validator-citizen': ('CLAWX_VALIDATOR', ['config_validate', 'config_drift_detect', 'config_guard', 'schema_validate', 'm3_branch_validate', 'm3_loop_validate', 'm3_synapse_validate', 'm3_tree_validate'], ['kilo_config_fix', 'schema_validation', 'm3_branch_mapping', 'm3_loop_session', 'm3_synapse_propagation'], ['kilo.jsonc', 'kilo.schema.json', 'validate_config_schema.ps1', 'dax_sot.db']),
}

for skill_id, (cid, caps, inv, deps) in all_skills.items():
    conn.execute("""INSERT INTO skills VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (skill_id, skill_id.replace('-', ' ').title(), cid,
         json.dumps(caps), json.dumps(inv), json.dumps(deps),
         f'{skill_id}/', '1.0.0', now, now))

# ---------- ADR ----------
all_adr = [
    ('ADR-CLINE-KILO-INTEGRATION', 'Intégration Cline comme agent Kilo / Citizen ENV2', 'accepted', '0xADR_CLINE_KILO_INTEGRATION_20261210', 'GOVERNANCE-HUB', 'ADR/ADR-CLINE-KILO-INTEGRATION.md'),
    ('ADR-CLINE-CDP-NAVIGATION', 'Navigation CDP de haut niveau', 'proposed', '0xADR_CLINE_CDP_NAVIGATION_20261210', 'GOVERNANCE-HUB', 'ADR/ADR-CLINE-CDP-NAVIGATION.md'),
    ('ADR-CLINE-DEV-AUTONOMY', 'Autonomie de Cline en tant que développeur', 'proposed', '0xADR_CLINE_DEV_AUTONOMY_20261210', 'GOVERNANCE-HUB', 'ADR/ADR-CLINE-DEV-AUTONOMY.md'),
    ('ADR-MERGE-KEEPER', 'Gardien d\'autonomie du merge (V1 : pas de push autonome)', 'proposed', '0xADR_MERGE_KEEPER_20261211', 'GOVERNANCE-HUB', 'ADR/ADR-MERGE-KEEPER.md'),
    ('ADR-M3-DRIVER', 'Primitives M3 Driver pour topologies CDP', 'proposed', '0xADR_M3_DRIVER_20261211', 'GOVERNANCE-HUB', 'ADR/ADR-M3-DRIVER.md'),
    ('ADR-M3-LOOP', 'Boucles de feedback M3 pour autopoïèse', 'proposed', '0xADR_M3_LOOP_20261211', 'GOVERNANCE-HUB', 'ADR/ADR-M3-LOOP.md'),
    ('ADR-M3-BRANCH', 'Mapping branches M3 ↔ git', 'proposed', '0xADR_M3_BRANCH_20261211', 'GOVERNANCE-HUB', 'ADR/ADR-M3-BRANCH.md'),
    ('ADR-M3-TREE', 'Invariants de structure M3 et acyclicité', 'proposed', '0xADR_M3_TREE_20261211', 'GOVERNANCE-HUB', 'ADR/ADR-M3-TREE.md'),
    ('ADR-M3-SYNAPSE', 'Communication inter-nœuds M3 et propagation preuves', 'proposed', '0xADR_M3_SYNAPSE_20261211', 'GOVERNANCE-HUB', 'ADR/ADR-M3-SYNAPSE.md'),
]

for aid, title, st, ih, repo, path in all_adr:
    conn.execute("INSERT INTO adr VALUES (?,?,?,?,?,?,?,?)", (aid, title, st, ih, repo, path, now, now))

conn.commit()
print(f"Citizens: {conn.execute('SELECT COUNT(*) FROM citizens').fetchone()[0]}")
print(f"Skills: {conn.execute('SELECT COUNT(*) FROM skills').fetchone()[0]}")
print(f"Règles: {conn.execute('SELECT COUNT(*) FROM rules').fetchone()[0]}")
print(f"ADR: {conn.execute('SELECT COUNT(*) FROM adr').fetchone()[0]}")
print(f"Primitives M3: {conn.execute('SELECT COUNT(*) FROM m3_primitives').fetchone()[0]}")
conn.close()
print("Base DAX créée avec succès.")
