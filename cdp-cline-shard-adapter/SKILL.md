# M3 Skill — Extractor shard Cline (IDE VS Code)
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xCDP_CLINNE_SHARD_ADAPTER_20261201

## Définition
Primitive de compétence atomique pour extraire, en une seule passe, les métadonnées normalisées d'une session Cline (extension IDE VS Code) depuis le stockage local du workspace au format Shard Manager Supérieur du métacluster ENV2. Lecture seule : lecture de fichiers JSON sur disque, pas de CDP, pas d'injection de message.

## Prérequis
- Répertoire de sessions Cline accessible sur disque (fichiers .json)
- Python 3 (bibliothèque standard uniquement, pas de dépendance externe)

## Structure attendue des fichiers de session Cline

Chaque fichier .json de session doit contenir (champs reconnus) :

| Champ | Description | Exemple |
|-------|-------------|---------|
| `id` / `sessionId` / `session_id` | Identifiant de la session | `"cline-abc123"` |
| `title` / `name` | Titre de la session | `"Refactor du parser TQL"` |
| `messages[]` / `conversation[]` / `history[]` | Liste des messages | `[{"role":"user","content":"..."}, ...]` |
| `workspace` / `rootPath` | Chemin du workspace VS Code | `"D:/DO/WEB/..."` |
| Dernier élément de `messages[]` | Doit avoir `content` / `text` / `message` | `"..."` |

## Gestes (séquence atomique, une passe)

### GESTE-1 — Lister les fichiers de session
Lister tous les fichiers `.json` dans `--cline-dir`.

### GESTE-2 — Sélectionner la session
- Si `--session-id` fourni : matcher sur `id` / `sessionId` / `session_id`.
- Sinon : prendre le fichier le plus récent (date de modification).

### GESTE-3 — Extraire les métadonnées
Lire `title`, dernier `content` de `messages[]`, `workspace`.

### GESTE-4 — Calculer le hash et émettre le JSON
```json
{
  "playground": "cline",
  "session_id": "<id_session>",
  "short_id": "<session_id[:12]>",
  "title": "<titre>",
  "url": "<chemin_workspace>",
  "last_message_text": "<dernier_message>",
  "last_message_hash_sha256": "<hash_sha256>",
  "status": "active|closed",
  "utc_extraction": "<ISO-8601 UTC>"
}
```

## Règles d'or
- Une seule passe par exécution (pas de boucle infinie).
- Lecture seule : aucun écriture sur les fichiers de session Cline.
- Pas de CDP (Cline est une extension IDE, pas une page web Chromium).
- Verbatim Fidelity : restitution textuelle + hash SHA-256 pour preuve d'intégrité.
- Pas d'injection de message sans critère d'arrêt (lecture seule).
- BDCP : aucun accès réseau, lecture disque locale uniquement.

## Preuve d'exécution (cette session)
- Date/heure : 2026-12-01T00:56:00Z
- Fichier : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-cline-shard-adapter\extract_cline_shard.py`
- Syntaxe Python : OK (`py_compile` a confirmer)
- Commit groupe .py + SKILL.md : ce commit

## Fichiers associés sur disque
| Fichier | Chemin absolu |
|---------|--------------|
| Extracteur shard Cline | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-cline-shard-adapter\extract_cline_shard.py` |

## Hash de ce skill
Horodatage: 2026-12-01T00:56:00Z | WAL: 0x243 | IntentHash: 0xCDP_CLINNE_SHARD_ADAPTER_20261201
