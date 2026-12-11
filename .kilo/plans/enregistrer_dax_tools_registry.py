import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db")
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

conn = sqlite3.connect(str(DB))
conn.execute("PRAGMA journal_mode = WAL")

# Créer la table tools_registry si elle n'existe pas
conn.execute("""
CREATE TABLE IF NOT EXISTS tools_registry (
    tool_id TEXT PRIMARY KEY,
    nom TEXT NOT NULL,
    domaine TEXT NOT NULL,
    territoire TEXT NOT NULL,
    type TEXT NOT NULL,
    commande TEXT,
    version TEXT NOT NULL DEFAULT '1.0.0',
    statut TEXT NOT NULL DEFAULT 'actif',
    enregistre_le TEXT,
    dependances TEXT,
    code_sortie_desc TEXT,
    enregistre_par TEXT
)
""")

# Insérer dax-rule-validator
conn.execute("""
INSERT OR REPLACE INTO tools_registry VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
""", (
    "dax-rule-validator",
    "dax-rule-validator",
    "validation",
    "hors_navigateur",
    "binaire_rust",
    "dax-rule-validator.exe --db <chemin_dax_sot.db>",
    "1.0.0",
    "actif",
    now,
    '["dax_sot.db"]',
    '{"0": "OK", "1": "invariante_violée", "2": "erreur_interne"}',
    "ingenierie_nomenclature"
))

conn.commit()

# Vérifier
print("Outils enregistrés:")
for row in conn.execute("SELECT tool_id, domaine, territoire, statut FROM tools_registry"):
    print(f"  {row[0]} | {row[1]} | {row[2]} | {row[3]}")

conn.close()
print("Enregistrement DAX terminé avec succès.")
