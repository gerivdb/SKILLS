---
name: mcp-filesystem-server
description: >
  Serveur MCP filesystem scope par strate L*. Restreint les acces fichiers
  aux racines declares (C:\DevTools et D:\DO\WEB\TOOLS\L{0-6}) afin d'eviter
  toute recherche glob vaste hors des strates connues.
version: "1.0.0"
status: active
intent_hash: 0xMCP_FILESYSTEM_SERVER_20261212
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/mcp-filesystem-server/SKILL.md
triggers:
  - "mcp filesystem"
  - "allowed directories"
  - "scopes strates"
  - "mcp serveur fichier"
tools:
  - write
  - bash
citizen: "PRIMUS"
layer: "L4"
---

# Skill - mcp-filesystem-server

> **Verdict** : **SKILL D'EXECUTION** - Serveur MCP filesystem scope par strate.

---

## Objectif

Declarer un serveur MCP filesystem dans `C:\DevTools\.mcp.json` dont
`allowedDirectories` couvre `C:\DevTools` et `D:\DO\WEB\TOOLS\L{0-6}`.
Toute operation filesystem via MCP est cantonnee aux racines declarees, ce qui
supprime le besoin de recherches glob vastes sur l'arborescence entière.

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `mcp_json_path` | Path | Chemin du .mcp.json a editer (defaut: `C:\DevTools\.mcp.json`) |
| `allowed_directories` | list[str] | Racines autorisees (defaut: strates L* + C:\DevTools) |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `C:\DevTools\.mcp.json` | file | Fichier MCP mis a jour avec le serveur filesystem |
| `mcp_server.py` | file | Implentation du serveur MCP filesystem |

---

## Configuration .mcp.json cible

```json
{
  "mcpServers": {
    "notebooklm": { ... },
    "filesystem": {
      "command": "python",
      "args": [
        "D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS/native/gericode/mcp-filesystem-server/mcp_server.py"
      ],
      "allowedDirectories": [
        "C:/DevTools",
        "D:/DO/WEB/TOOLS/L0-CANON",
        "D:/DO/WEB/TOOLS/L1-INFRA",
        "D:/DO/WEB/TOOLS/L2-PLATFORM",
        "D:/DO/WEB/TOOLS/L3-CITIZENS",
        "D:/DO/WEB/TOOLS/L4-TOOLS",
        "D:/DO/WEB/TOOLS/L5-ARCHIVE",
        "D:/DO/WEB/TOOLS/L6-WORK"
      ]
    }
  }
}
```

---

## Regles

1. `allowedDirectories` doit couvrir exactement les racines declarees, sans joker.
2. Toute requete MCP `read`/`write`/`glob`/`grep` doit valider que la cible est
   sous l'une des racines autorisees (sinon refus).
3. Ne jamais ajouter de racine hors `C:\DevTools` et `D:\DO\WEB\TOOLS\L*`.
4. Sauvegarder `.mcp.json` avant modification (rollback possible).
5. Le serveur utilise `pythonw` / creation de processus sans fenetre visible
   (règle win32-hidden-window-enforcement).

---

## Exemple d'usage

```bash
# Declarer le serveur filesystem dans .mcp.json
python mcp_server.py --declare --mcp-json C:/DevTools/.mcp.json
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_declare_filesystem` | Ajout serveur dans .mcp.json | Serveur present |
| `test_allowed_dirs_strates` | allowedDirectories couvre L* | 7 strates presentes |
| `test_path_rejection` | Chemin hors racines refuse | Erreur refusee |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-2001   C:\DevTools\.mcp.json declare un serveur filesystem                |
| P-2002   allowedDirectories couvre C:\DevTools + 7 strates L*               |
| P-2003   Aucun chemin hors racines declarees n'est accessible               |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | .mcp.json declare le serveur filesystem |
| [OK] | P-2001, P-2002, P-2003 passent |
| [OK] | Sauvegarde de .mcp.json conservee avant modification |

---

## Rollback

Restaurer la sauvegarde de `C:\DevTools\.mcp.json` faite avant modification.

---

## References

- `C:\DevTools\.mcp.json`
- `C:\Users\GG\.kilocode\rules\win32-hidden-window-enforcement.md`
- `C:\Users\GG\.kilocode\rules\explicit-path-compliance.md`
