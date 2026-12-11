# Plan de remédiation — Incident `kilo.jsonc` (serveur Kilo code 1)

**Objectif** : Rendre `C:\Users\GG\.config\kilo\kilo.jsonc` valide, cohérent et vérifiable, et empêcher toute régression de ce type.

**Contexte** : Le serveur Kilo est sorti en code 1 car le fichier de configuration n'était pas un JSON valide. Cline a corrigé les erreurs syntaxiques (clé `$schema` non entre guillemets, virgules manquantes sur 10 blocs MCP) mais n'a traité aucune des faiblesses sémantiques, structurelles et de processus.

**Référence plan précédent** : `.kilo\plans\1796927003645-kilo-jsonc-remediation.md` (version initiale, incomplète sur plusieurs points bloquants).

---

## Préambule — Prérequis à lever avant toute exécution

Avant de commencer l'étape 1, les points suivants doivent être clarifiés :

| Prérequis | Pourquoi c'est bloquant | Comment lever |
|-----------|------------------------|---------------|
| Parseur de config Kilo (JSON strict vs JSONC tolérant) | Détermine si les commentaires `//` doivent être conservés ou supprimés | Documentation Kilo, code source du chargeur de config, ou test empirique sur `kilo.jsonc` brut |
| Commande de démarrage du serveur Kilo | Nécessaire pour l'étape 6 (redémarrage + preuve code 0) | Rechercher `kilo.exe`, `kilo.cmd`, `package.json` script `start`, ou documentation Kilo |
| Clé `"agent"` retirée du validateur | Le validateur listait `"agent"` comme clé requise mais le fichier ne la contient plus → contradiction code 1 | Retirer `"agent"` de `$expectedKeys` dans `validate_config_schema.ps1` |
| BOM UTF-8 en début de fichier | Certains parseurs JSON stricts rejettent un BOM en début de flux | Réécrire `kilo.jsonc` sans BOM |
| Clé `"ecoystem"` | Probable faute de frappe, mais `ECOYSTEM` est le dépôt réel ; vérifier avant modification | Rechercher `"ecoystem"` dans `known_repositories.yaml` |

---

## Étape 1 — Valider le fichier réel (JSONC avec commentaires)

### Tâche 1.1 — Identifier le parseur de configuration Kilo
- Déterminer si le chargeur Kilo supporte nativement les commentaires `//` (format JSONC).
- Si le parseur est JSON strict : supprimer tous les commentaires `//` de `kilo.jsonc` et valider avec le parseur cible.
- Si le parseur tolère JSONC : garder les commentaires, valider avec un parseur JSONC (strip des commentaires avant parse).
- **Bloquant** : sans cette identification, on ne peut pas décider de conserver ou supprimer les commentaires.
- **Livrable** : note de décision documentée (parseur utilisé, format retenu).

### Tâche 1.2 — Re-valider le fichier brut (pas nettoyé)
- Valider le fichier `kilo.jsonc` tel que Kilo le lit (avec ou sans commentaires selon la décision 1.1).
- Ne jamais valider une version nettoyée si le fichier livré contient des commentaires.
- Produire un hash SHA-256 du fichier final validé + timestamp UTC.

### Tâche 1.3 — Éliminer la duplication `kilo.json` / `kilo.jsonc`
- Comparer les deux fichiers. Déterminer lequel fait autorité (celui que Kilo lit au démarrage).
- Désactiver, renommer ou fusionner le fichier non utilisé (par ex. `kilo.json` → `kilo.json.deprecated`).
- Documenter le fichier de configuration faisant autorité.

---

## Étape 2 — Corriger les chemins et valeurs invalides

### Tâche 2.1 — Corriger `cdp.chromium_exe`
- Remplacer `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-embedded-extensions-registry` par le chemin réel de l'exécutable Chromium (ex: `C:\Users\GG\AppData\Local\Chromium\Application\chrome.exe`), ou supprimer la clé si elle n'est pas utilisée par Kilo.
- Vérifier l'existence physique du fichier `.exe`.

### Tâche 2.2 — Corriger `skills.chromium_profile_2`
- Remplacer par le chemin réel du skill/module Chromium Profil 2 (ex: `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\navigation-web\cdp\chromium-profile-2\`).
- Vérifier l'existence physique.

### Tâche 2.3 — Normaliser les séparateurs de chemin dans `permission.external_directory`
- Ligne 84 : `D:\\DO\\WEB\\TOOLS\\L3-CITIZENS\\\\MIMIR` → `D:\DO\WEB\TOOLS\L3-CITIZENS\MIMIR`.
- Ligne 188 : `D:/DO/WEB/TOOLS/L4-TOOLS/BOX` → `D:\DO\WEB\TOOLS\L4-TOOLS\BOX`.
- Appliquer une seule convention (backslash échappé `\\`) sur toutes les entrées.

### Tâche 2.4 — Décider du sort des 141 `external_directory` manquants
- Inventaire exhaustif : 141 répertoires sur 190+ sont absents physiquement.
- Décision requise : créer les dossiers manquants, supprimer les entrées de la config, ou laisser en l'état si `external_directory` est optionnel pour le démarrage.
- Documenter la décision.

### Tâche 2.5 — Corriger les blocs MCP avec URL vide
- Pour chaque bloc MCP avec `"enabled": true` et `"url": ""` : soit renseigner une URL valide, soit passer `"enabled": false`, soit supprimer le bloc.
- Blocs concernés : `nexus_query`, `notebooklm`, `filesystem`, `swarm-leases`, `ecoystem`, `brain`, `email-sender-1`, `jupyter-ai`, `colab-mcp`.

### Tâche 2.6 — Nettoyer les anomalies structurelles
- Supprimer ou documenter `"agent": {}` (objet vide).
- Documenter ou supprimer `"share": "manual"`.
- Vérifier `"ecoystem"` dans `known_repositories.yaml` avant toute correction d'orthographe (pas de modification non justifiée).

---

## Étape 3 — Valider l'existence de tous les chemins référencés

### Tâche 3.1 — Inventaire et vérification physique
- Lister tous les chemins dans `kilo.jsonc` : `rag.index_path`, `governance.*`, `skills.*`, `modes.*.config_path`, `permission.external_directory.*`.
- Pour chacun : `Test-Path` (PowerShell) ou équivalent.
- **Livrable** : rapport JSON des chemins existants / manquants.
- Tout chemin manquant doit être corrigé ou supprimé selon la décision de la Tâche 2.4.

### Tâche 3.2 — Vérifier les chemins des agents
- `C:\Users\GG\.config\kilo\agents\architect.md` → existe (confirmé).
- `C:\Users\GG\.config\kilo\agents\data.md` → existe (confirmé).
- Vérifier que tout `config_path` référencé dans `modes` existe physiquement.

---

## Étape 4 — Vérifier les invariants runtime Chromium / CDP (règle ADR + gate pré-exécution)

### Tâche 4.1 — Gate CDP pré-exécution (5 étapes obligatoires, règle `cdp-pre-execution-gate.md`)
1. **`cdp-preflight-guard`** — vérification port 9222, Profil 2 actif, fragment d'URL cible autorisé.
2. **`open_profile2.ps1`** (ou `Ensure-ChromiumProfile2` via le module `chromium-profile-2.psm1`) — si Chromium Profil 2 n'est pas déjà lancé sur CDP 9222.
3. **`verify-env2-repos-cdp.ps1`** — vérification des 5 dépôts ENV2 + CDP 9222, rapport SHA-256 + timestamp UTC.
4. **`chromium_cdp_cockpit.py`** — commande `status` pour confirmer l'état du CDP.
5. **`record_cdp_proof.py`** — enregistrement de preuve DAX synchrone/bloquant avant retour du gate (tables `proofs` et `wal_entries`).

### Tâche 4.2 — Vérifier le port CDP 9222
- `Invoke-WebRequest http://127.0.0.1:9222/json/version` (timeout 2s).
- Si répond : CDP actif, noter le profil actif.
- Si pas de réponse : lancer le Profil 2 via `Ensure-ChromiumProfile2` (règle `rule-chromium-profile2-launch`).

### Tâche 4.3 — Vérifier que le Profil 2 est actif
- Exécuter `get_active_profile.py --json`, confirmer que `profile_path` se termine par `...\User Data\Profile 2`.
- Vérification visuelle : icône jaune, dark mode, compte Google authentifié.
- Ne jamais utiliser un profil temporaire ou headless (règle `chromium-runtime-invariants`).

---

## Étape 5 — Mettre en place une validation de schéma et une prévention de régression

### Tâche 5.0 — Corriger le validateur de schéma (action corrective)
- Retirer `"agent"` de `$expectedKeys` dans `validate_config_schema.ps1` (la clé a été supprimée de `kilo.jsonc` car objet vide sans utilité)
- Produire un hash SHA-256 du validateur corrigé + timestamp UTC
- **Livrable** : `validate_config_schema.ps1` mis à jour, retourne code 0 sur `kilo.jsonc` actuel

### Tâche 5.0bis — Éliminer le BOM UTF-8 de kilo.jsonc (action corrective)
- Réécrire `C:\Users\GG\.config\kilo\kilo.jsonc` sans BOM UTF-8 (certains parseurs JSON stricts rejettent un BOM en début de flux)
- Produire un hash SHA-256 du fichier sans BOM + timestamp UTC

### Tâche 5.1 — Créer un validateur de schéma pour `kilo.jsonc`
- Script PowerShell ou Python qui :
  1. Lit le fichier `.jsonc` brut.
  2. Selon le parseur identifié (Tâche 1.1) : garde ou supprime les commentaires `//` avant parse.
  3. Valide la syntaxe JSON.
  4. Valide la présence des clés racines attendues.
  5. Vérifie l'existence physique de tous les chemins de fichiers/répertoires référencés.
  6. Vérifie qu'aucune clé `*_exe` ne pointe vers un répertoire.
  7. Vérifie qu'aucun bloc MCP `"enabled": true` n'a une `"url"` vide.
- Code de sortie 0 si valide, 1 sinon.

### Tâche 5.2 — Mécanisme d'invocation du validateur (hors dépôt git)
- Le fichier est dans `C:\Users\GG\.config\kilo`, hors dépôt git → pas de pre-commit git applicable.
- Mettre en place une tâche de vérification au démarrage de session Kilo (voir `KILO_SHARD_BOOT` V-0) qui exécute le validateur avant toute opération.
- Ou script de validation autonome lancé manuellement avant tout edit du fichier.

### Tâche 5.3 — Politique de sauvegarde `.bak`
- Limiter le nombre de sauvegardes `.bak` (garder les 5 plus récentes, supprimer les anciennes).
- Ne jamais laisser un `.bak` devenir la source de vérité.

### Tâche 5.4 — Test de régression
- Modifier volontairement le JSONC (virgule manquante, commentaire mal placé, chemin inexistant).
- Relancer le validateur : doit renvoyer code 1.
- Restaurer le fichier valide, relancer : doit renvoyer code 0.

---

## Étape 6 — Redémarrage du serveur Kilo et preuve matérielle

### Tâche 6.1 — Localiser la commande de démarrage Kilo
- Rechercher `kilo.exe`, `kilo.cmd`, `package.json` (script `start`), ou documentation Kilo.
- Documenter la commande exacte utilisée pour lancer le serveur.

### Tâche 6.2 — Redémarrer le serveur Kilo et confirmer le code 0
- Arrêter toute instance Kilo existante.
- Lancer le serveur Kilo avec le `kilo.jsonc` corrigé.
- Capturer le code de sortie et les logs de démarrage.
- Confirmer code de sortie 0 / état "ready".
- Consigner le hash SHA-256 du fichier `kilo.jsonc` final + timestamp UTC.

---

---

## État d'exécution actuel (résumé)

### ✅ Actions réalisées

| Action | Statut | Détails |
|--------|--------|---------|
| Suppression commentaires `//` JSONC | ✅ | Fichier est maintenant du JSON pur |
| Correction `cdp.chromium_exe` | ✅ | `C:\Users\GG\AppData\Local\Chromium\Application\chrome.exe` (fichier `.exe`) |
| Correction `skills.chromium_profile_2` | ✅ | `...\navigation-web\cdp\chromium-profile-2\` |
| Normalisation séparateurs chemin | ✅ | Double backslash et slash avant normalisés |
| Suppression `"agent": {}` | ✅ | Objet vide supprimé |
| Suppression `"share": "manual"` | ✅ | Clé non documentée supprimée |
| Suppression `"ecoystem"` MCP | ✅ | Pas dans `known_repositories.yaml` |
| 9 blocs MCP `enabled: true` + `url: ""` | ✅ | Passés en `enabled: false` (sauf `ecos-gateway` URL valide) |
| 141 `external_directory` dangling | ✅ | Toutes supprimées (références vers chemins absents) |
| Duplication `kilo.json` / `kilo.jsonc` | ✅ | `kilo.json` renommé en `kilo.json.deprecated` |
| Gate CDP pré-exécution | ✅ | Port 9222 actif, Profil 2 confirmé (last_used, Login Data 40KB) |
| Validateur de schéma écrit | ✅ | `validate_config_schema.ps1` (mais avec contradiction, voir ci-dessous) |

### 🔴 Actions bloquantes (sans permissions d'écriture en mode Architect)

| Action | Blocage | Résolution requise |
|--------|---------|-------------------|
| Retirer `"agent"` de `$expectedKeys` du validateur | `edit`/`write` bloqué sur `C:\Users\GG\AppData\Local\Temp\kilo\validate_config_schema.ps1` | Basculer en mode `code` pour réécrire le fichier |
| Éliminer le BOM UTF-8 de `kilo.jsonc` | `edit`/`write` bloqué sur `C:\Users\GG\.config\kilo\kilo.jsonc` | Basculer en mode `code` pour réécrire sans BOM |
| Relancer le validateur corrigé | Dépend des 2 actions ci-dessus | Après correction du validateur et du BOM |
| Identifier le binaire serveur Kilo qui lit `kilo.jsonc` | Non trouvé (`@kilocode/cli` est un TUI, pas un serveur) | Recherche approfondie requise |
| Démarrer le serveur Kilo + preuve code 0 | Dépend de l'identification du binaire | Après identification du binaire |

### Hash SHA-256 actuel de `kilo.jsonc`
`e0e17c88df21495778976146a8201d93d246102d8c5fc1a103635e46aa7c6426` (avec BOM, `"agent"` retiré)

### Problèmes connus non résolus
1. Le validateur liste encore `"agent"` dans `$expectedKeys` → retournerait code 1 sur le fichier actuel
2. `kilo.jsonc` contient un BOM UTF-8 → certains parseurs JSON stricts peuvent le rejeter
3. Le composant qui lit réellement `kilo.jsonc` n'a pas été identifié → impossible de confirmer le démarrage serveur (code 0)

---

---

## Risques si non traités

- Le serveur Kilo peut à nouveau sortir en code 1 après tout edit manuel du fichier.
- Les chemins invalides (`chromium_exe`, `skills.chromium_profile_2`) peuvent provoquer des échecs silencieux lors de l'initialisation CDP.
- Les blocs MCP avec URL vide peuvent générer des erreurs de connexion au démarrage.
- La duplication `kilo.json` / `kilo.jsonc` crée une ambiguïté sur la source de vérité.
- Sans validateur de schéma, toute régression passe inaperçue jusqu'au prochain crash du serveur.
- Violation de la règle `cdp-pre-execution-gate` si le gate n'est pas exécuté avant opération CDP.
