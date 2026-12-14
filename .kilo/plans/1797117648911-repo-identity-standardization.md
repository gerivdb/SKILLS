# Plan — Standardisation des identités de dépôt (REPO.yaml)

## Contexte

L'utilisateur a passé le contexte en Act mode pour exécuter un plan d'action concret sur les identités de dépôt de l'écosystème gerivdb, sous `D:\DO\WEB\TOOLS\L4-TOOLS\`.

État vérifié des fichiers existants (lu en session) :

| Dépôt | Fichier | Contenu pertinent | Statut |
|-------|---------|-------------------|--------|
| CTULU | `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\.repo-identity.yaml` | `stratum: L4-TOOLS` (ligne 8), `version: "2.0.0"` (ligne 5) | ✅ Déjà conforme — aucune modification |
| KALA | `D:\DO\WEB\TOOLS\L4-TOOLS\KALA\REPO.yaml` | `stratum: L4-DEVTOOLS` (ligne 3) | ✅ Déjà conforme — aucune modification |
| TRIX | `D:\DO\WEB\TOOLS\L4-TOOLS\TRIX\.repo-identity.yaml` | `stratum: L4-TOOLS` (ligne 35), `version: "1.0.0"` (ligne 36) | ✅ Déjà conforme — aucune modification |
| INFX | `D:\DO\WEB\TOOLS\L4-TOOLS\INFX\REPO.yaml` | Registre enveloppant `repos: INFX: {...}`, pas de `stratum` ni `version` d'identité | ⚠️ Laissé inchangé — en attente de la norme `REPO-STANDARD.yaml` |

Les 5 dépôts suivants n'existent pas encore (ni répertoire, ni fichier d'identité) : **RHAI, BOINC-LLM-P2P, DAX, KIVA, QUANTX**.

## Décisions confirmées par l'utilisateur

1. **INFX** : laissé inchangé. C'est un schéma non standard (enveloppe `repos: INFX: {...}`). Aucune modification au cas par cas sans norme définie. À inscrire dans un `gap-report.yaml` avec `deviation: true` en attendant `REPO-STANDARD.yaml`.
2. **CTULU, KALA, TRIX** : aucune modification nécessaire (déjà conformes au standard `stratum` + `version`).
3. **5 nouveaux fichiers** à créer sous `D:\DO\WEB\TOOLS\L4-TOOLS\<NOM>/REPO.yaml` avec stratum `L4-TOOLS` et version `"1.0.0"`.
4. Le plan initial mentionnait `strata: L2 → stratum: L4-TOOLS` sur CTULU, mais c'était basé sur une version obsolète. L'état actuel est déjà conforme.

## Tâches à exécuter (par un agent d'implémentation)

### Tâche 1 — Créer les 5 répertoires et fichiers REPO.yaml

Pour chacun des 5 dépôts : RHAI, BOINC-LLM-P2P, DAX, KIVA, QUANTX.

Chemin : `D:\DO\WEB\TOOLS\L4-TOOLS\<NOM>/REPO.yaml`

Template de contenu (remplacer `<NOM>`) :

```yaml
name: <NOM>
stratum: L4-TOOLS
version: "1.0.0"
status: active
description: Dépôt <NOM> — strate L4-TOOLS
```

| Dépôt | Chemin complet | stratum | version |
|-------|---------------|---------|---------|
| RHAI | `D:\DO\WEB\TOOLS\L4-TOOLS\RHAI\REPO.yaml` | L4-TOOLS | "1.0.0" |
| BOINC-LLM-P2P | `D:\DO\WEB\TOOLS\L4-TOOLS\BOINC-LLM-P2P\REPO.yaml` | L4-TOOLS | "1.0.0" |
| DAX | `D:\DO\WEB\TOOLS\L4-TOOLS\DAX\REPO.yaml` | L4-TOOLS | "1.0.0" |
| KIVA | `D:\DO\WEB\TOOLS\L4-TOOLS\KIVA\REPO.yaml` | L4-TOOLS | "1.0.0" |
| QUANTX | `D:\DO\WEB\TOOLS\L4-TOOLS\QUANTX\REPO.yaml` | L4-TOOLS | "1.0.0" |

### Tâche 2 — Valider les 5 fichiers avec yaml.safe_load

Exécuter pour chacun des 5 fichiers :

```powershell
python -c "import yaml; d = yaml.safe_load(open(r'<chemin>')); print('<NOM> OK:', d)"
```

Vérifier que chaque fichier se charge sans erreur et contient les clés `name`, `stratum`, `version`, `status`.

### Tâche 3 — Constater l'absence de modification sur CTULU/KALA/TRIX/INFX

Aucune action sur ces 4 fichiers. Les laisser en l'état.

## Risques

- Les 5 répertoires cibles n'existent pas encore : il faut les créer avant d'y écrire `REPO.yaml`.
- Le stratum `L4-TOOLS` est cohérent avec l'emplacement physique sous `L4-TOOLS/`. Si un dépôt doit appartenir à une autre strate, il doit être créé sous la strate correspondante (`L0-CANON/`, `L1-INFRA/`, etc.) et le stratum adapté.
- INFX reste non conforme au standard plat (enveloppe) : à traiter ultérieurement via `REPO-STANDARD.yaml` ou `gap-report.yaml`.

## Validation de succès

- 5 fichiers `REPO.yaml` créés et lisibles.
- `yaml.safe_load` réussit sur chacun (exit 0, pas d'exception).
- Chaque fichier contient `name`, `stratum: L4-TOOLS`, `version: "1.0.0"`, `status: active`.
- CTULU, KALA, TRIX, INFX inchangés.

## Questions ouvertes / hors scope

- Écriture du `REPO-STANDARD.yaml` (norme canonique) : hors scope de ce plan, à traiter séparément.
- Platification ou dérogation pour INFX : hors scope, en attente de la norme.
- Choix de strate alternative pour un des 5 dépôts : confirmer si `L4-TOOLS` convient pour tous.
