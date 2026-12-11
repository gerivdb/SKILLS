# Skill : manager-engine

## Identification
- **Nom** : manager-engine
- **Version** : 1.0.0
- **Statut** : active
- **Date** : 2026-11-26
- **IntentHash** : `0xMANAGER_ENGINE_SKILL_20261126`
- **Auteur** : Kilocode (Shard G, ENV3)
- **Dépôt source** : gerivdb/ENV3-repo
- **Chemin source** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\manager-engine\SKILL.md`
- **Couche** : L4-TOOLS

## Description
Orchestrateur de haut niveau qui fait le pont entre le Shard Manager (logique/sessions, chez GeriCode) et les Agent Managers (physique/worktrees, chez ENV3-repo et GeriCode). Permet la détection des fermetures de session, le nettoyage des worktrees physiques, la prise de baux swarm (protocole GEN-013) et le routage vers les modes Kilocode.

## Triggers
- "manager engine"
- "shard manager"
- "agent manager"
- "worktree cleanup"
- "kilo session close"
- "kilo.session.close"
- "swarm lease"
- "mode dispatch"

## Anti-triggers
- Aucun

## Dépendances
- `balise.ps1` (baux swarm, protocole GEN-013)
- `shard_manager.py` (GeriCode/scripts/, gestion des sessions logiques)
- `shard-to-agent-bridge.ps1` (ENV3-repo/.kilo/scripts/, pont vers AM GeriCode)
- `manager-engine.ps1` (ENV3-repo/.kilo/scripts/, moteur principal)
- `kilo.db` (ENV3-repo/.kilo/, source de vérité des sessions)

## Interface
Le skill invoque le script `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilo\scripts\manager-engine.ps1` avec les fonctions suivantes :
- `Invoke-ShardClose` — Détecte la fermeture de session (kilo.db / WAZAA)
- `Invoke-WorktreeCleanup` — Nettoie le worktree physique via l'AM de GeriCode
- `Invoke-SwarmLease` — Prend un bail swarm via balise.ps1 avant mutation cross-repo
- `Invoke-ModeDispatch` — Route vers le bon mode Kilocode selon le contexte

## Cycle de vie (G-PROOF)
Chaque action du skill produit une entrée WAL 0x243 dans `EVIDENCE.md` avec :
- Nom de l'opération
- Hash SHA-256 recalculé sur le fichier résultat
- Code de retour (exit code)
- Horodatage UTC
- Fichier modifié

## Contraintes (Zone Rouge)
- Aucun `git commit --no-verify` systématique
- Aucune mutation des worktrees de GeriCode sans bail swarm conjoint (GEN-013)
- Le noyau nodejs de GeriCode (`@kilocode/plugin 7.4.17`) ne doit pas être mélangé avec le noyau bun du VSIX Kilocode
- BDCP : interdiction de lancer `chrome.exe` manuellement

## Exemple d'invocation
```powershell
pwsh -File "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilo\scripts\manager-engine.ps1" -Context ENV3
```

## Preuve d'exécution
Chaque exécution doit être tracée dans `EVIDENCE.md` (WAL 0x243) avec hash SHA-256 recalculé sur le fichier actuel sur disque.

## Rôle cross-repo (mention d'architecte)

Ce skill fait le **pont cross-repo** entre :
- **Shard Manager** (logique/sessions) → chez GeriCode (`scripts/shard_manager.py`)
- **Agent Manager ENV3** (physique/worktrees) → chez ENV3-repo (`.kilo/agent-manager.json`, vide)
- **Agent Manager GeriCode** (physique/worktrees, 9 worktrees, noyau nodejs) → chez GeriCode (`.kilo/agent-manager.json`)

Il est invoqué depuis **ENV3-repo** (Shard G) mais opère sur les deux Agent Managers via baux swarm (`balise.ps1`, protocole GEN-013). Ce n'est **pas** un skill spécifique à un seul repo : il est enregistré une seule fois dans le registre central (`L4-TOOLS/SKILLS/manager-engine`) et accessible depuis n'importe quel repo par lien symbolique (`skill-activation.yaml`).
