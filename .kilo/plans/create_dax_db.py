#!/usr/bin/env python3
"""Création rapide de la base DAX SOT à partir des CITIZEN.md existants."""
import sqlite3, json, re
from pathlib import Path
from datetime import datetime, timezone

DB = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db")
CITIZENS_DIR = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens")
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

if DB.exists():
    DB.unlink()

conn = sqlite3.connect(str(DB))
conn.execute("PRAGMA journal_mode = WAL")
conn.executescript("""
CREATE TABLE citizens (
    id TEXT PRIMARY KEY, name TEXT, role TEXT, stratum TEXT, status TEXT,
    path TEXT, entry_point TEXT, intent_hash TEXT, wal_ref TEXT,
    created TEXT, updated_at TEXT, rules_ref TEXT
);
CREATE TABLE rules (
    rule_id TEXT PRIMARY KEY, description TEXT, source_file TEXT,
    severity TEXT, updated_at TEXT
);
CREATE TABLE adr (
    adr_id TEXT PRIMARY KEY, title TEXT, status TEXT, intent_hash TEXT,
    repository TEXT, path TEXT, created TEXT, updated_at TEXT
);
""")

rules_ref_map = {
    'CLINE': ['RULE-CDP-001', 'RULE-AUTH-002', 'RULE-GOV-003'],
    'CLINE_CDP_NAVIGATOR': ['RULE-CDP-001', 'RULE-AUTH-002', 'RULE-NOHEADLESS-007'],
    'CLINE-DEV': ['RULE-CDP-001', 'RULE-GOV-003', 'RULE-NOFORCE-004', 'RULE-NOBINARY-005', 'RULE-SWARM-006'],
    'MERGE_KEEPER': ['RULE-GOV-003', 'RULE-NOFORCE-004', 'RULE-NOBINARY-005'],
    'SWARM_LEASE_MANAGER': ['RULE-SWARM-006'],
    'KIVA_CI_RUNNER': ['RULE-SWARM-006'],
    'MERGE_REVIEWER': ['RULE-GOV-003', 'RULE-NOFORCE-004'],
    'KILO_CONFIG_GUARDIAN': ['RULE-PATH-008'],
    'CITIZEN_AUDITOR': ['RULE-GOV-003', 'RULE-NOBINARY-005'],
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

for cid, rules in rules_ref_map.items():
    # Trouver le répertoire
    found = None
    for cand in [cid.lower(), cid.lower().replace('_','-'), cid.lower().replace('-','_')]:
        d = CITIZENS_DIR / cand
        if d.exists() and (d / "CITIZEN.md").exists():
            found = d; break
    if not found:
        print(f"SKIP {cid}: répertoire introuvable")
        continue
    data = parse_md(found / "CITIZEN.md")
    conn.execute("""INSERT INTO citizens VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (data.get('id',cid), data.get('name',cid), data.get('role',''),
         data.get('stratum','L3_EMERGENCE'), data.get('status','active'),
         data.get('path',f'citizens/{cid.lower()}/'), data.get('entry_point',''),
         data.get('intent_hash',''), data.get('wal_reference',''),
         data.get('created',now), now, json.dumps(rules)))

# Règles invariantes
for rid, desc, sev in [
    ('RULE-CDP-001','Toute opération CDP agentique sur le Profil 2 uniquement (port 9222)','critical'),
    ('RULE-AUTH-002','Interdiction d’utiliser des profils Chromium temporaires ou headless','critical'),
    ('RULE-GOV-003','Préfixe de commit [GOV] obligatoire pour toute modification de gouvernance','high'),
    ('RULE-NOFORCE-004','Interdiction de git push --force sans vérification des étapes 1-3','high'),
    ('RULE-NOBINARY-005','Interdiction de commiter des binaires (*.snapshot, *.pkl, *.db)','medium'),
    ('RULE-SWARM-006','Vérification SWARM (swarm_check.py --reserve) avant toute action sur un repo','high'),
    ('RULE-NOHEADLESS-007','Interdiction de --headless sauf ordre explicite écrit de l’utilisateur','critical'),
    ('RULE-PATH-008','Explicit Path Compliance : utiliser le chemin utilisateur tel quel','medium')]:
    conn.execute("INSERT INTO rules VALUES (?,?,?,?,?)", (rid, desc, None, sev, now))

# ADR
for aid, title, st, ih in [
    ('ADR-CLINE-KILO-INTEGRATION','Intégration Cline comme agent Kilo / Citizen ENV2','accepted','0xADR_CLINE_KILO_INTEGRATION_20261210'),
    ('ADR-CLINE-CDP-NAVIGATION','Navigation CDP de haut niveau','proposed','0xADR_CLINE_CDP_NAVIGATION_20261210'),
    ('ADR-CLINE-DEV-AUTONOMY','Autonomie de Cline en tant que développeur','proposed','0xADR_CLINE_DEV_AUTONOMY_20261210'),
    ('ADR-MERGE-KEEPER','Gardien d\'autonomie du merge (V1 : pas de push autonome)','proposed','0xADR_MERGE_KEEPER_20261211')]:
    conn.execute("INSERT INTO adr VALUES (?,?,?,?,?,?,?,?)", (aid,title,st,ih,'GOVERNANCE-HUB',f'ADR/{aid}.md',now,now))

conn.commit()
print(f"Citizens: {conn.execute('SELECT COUNT(*) FROM citizens').fetchone()[0]}")
print(f"Règles: {conn.execute('SELECT COUNT(*) FROM rules').fetchone()[0]}")
print(f"ADR: {conn.execute('SELECT COUNT(*) FROM adr').fetchone()[0]}")
conn.close()
print("Base DAX créée avec succès.")
