# Skills M3 — ENV3→ENV2

Ce dépôt contient les skills M3 (ENV3→ENV2) avec contrôle BDCP intégré.

## Skills disponibles

| Skill | Chemin | Contrôle BDCP |
|-------|--------|---------------|
| `m3-template-compiler` | `m3-template-compiler/` | ✅ Port 127.0.0.1:9222 vérifié |
| `m3-proof` | `m3-proof/` | ✅ Port 127.0.0.1:9222 vérifié |
| `m3-citizen` | `m3-citizen/` | ✅ Port 127.0.0.1:9222 vérifié |
| `m3-git-sync` | `m3-git-sync/` | ✅ Port 127.0.0.1:9222 vérifié |
| `m3-pwsh7` | `m3-pwsh7.ps1` | Wrapper PowerShell 7 |

## Contrôle BDCP

Tous les skills M3 incluent un contrôle BDCP avant exécution :
1. Vérification du port CDP `127.0.0.1:9222` (Profil 2)
2. Blocage si le port est injoignable (pas de requête réseau directe)
3. Exécution via `cmd /c pwsh -WindowStyle Hidden`

## Utilisation

```powershell
# Exécuter un skill M3 avec contrôle BDCP
pwsh -NoProfile -WindowStyle Hidden -File m3-template-compiler/m3-template-compiler.ps1 -Mode Write
```

## Tests

Les tests unitaires se trouvent dans le dépôt CTULU :
- `CTULU/tests/m3-template-compiler.test.ps1`
- `CTULU/tests/m3-proof.test.ps1`

## Logging

Chaque exécution génère un log JSON dans :
- `CTULU/logging/m3-execution-<date>.jsonl`

## Gouvernance

- ADR : ADR-0218-strate-coordination-dax (accepted)
- INTENT : INTENT-20261203-dom-discovery-autopoietique (proposed)
- PRD-MOC : PRD-MOC-GEN-116-DOM-DISCOVERY-AUTOPOIETIQUE-20261203 (proposed)
