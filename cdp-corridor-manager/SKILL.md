---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CDP_CORRIDOR_MANAGER_20261201
status: active
name: cdp-corridor-manager
description: "Gestionnaire de cycle de vie des corridors CDP (isolated tabs). Crée, valide, liste, nettoie les corridors. Garde-fou verify_tab_url_fragment() centralisé. Intégré à cdp_gateway_kilo.py."
location: "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-corridor-manager\scripts\corridor_manager.py"
corridor_logic: "bae6bd6aab4e9ecf"
cdp_port: 9222
cdp_host: "127.0.0.1"
untracked: false
---

# SKILL — CDP Corridor Manager

## Objectif

Centralise la gestion des **corridors CDP** (fragments d'URL `#corridor-name`) pour l'isolation des onglets entre shards/extensions. Fournit : création, validation, liste, nettoyage, et le garde-fou `verify_tab_url_fragment()` utilisé par `cdp_gateway_kilo.py`.

## Concepts

| Concept | Description |
|---------|-------------|
| **Corridor Logic** | Identifiant partagé (ex: `bae6bd6aab4e9ecf`) — logique de routing commune |
| **Corridor Fragment** | Fragment d'URL (ex: `#clawx-keep-kilo1`) — visible dans l'URL de l'onglet |
| **Corridor Complet** | `logic#fragment` (ex: `bae6bd6aab4e9ecf#clawx-keep-kilo1`) |
| **Cible** | Interface LLM (gemini, deepseek, qwen, keep) |

## Corridors actuels

| Corridor Fragment | Cibles | Usage |
|-------------------|--------|-------|
| `#clawx-dombridge-kilo1` | gemini, deepseek, qwen | CLAW-X principal (existant) |
| `#clawx-keep-kilo1` | keep | **NOUVEAU** — CLAW-X + Sidekeep-X sur Keep |
| `#sidekeep-solo` | keep | **NOUVEAU** — Sidekeep-X mode autonome |

## API Python

```python
from corridor_manager import CorridorManager, Corridor

mgr = CorridorManager(cdp_host="127.0.0.1", cdp_port=9222, logic="bae6bd6aab4e9ecf")

# Créer/enregistrer un corridor
corridor = mgr.register("keep", "clawx-keep-kilo1", ["keep"])

# Vérifier qu'un onglet existe pour ce corridor (garde-fou)
ok, tab = mgr.verify_tab_url_fragment(corridor.fragment)
if not ok:
    raise RuntimeError(f"Corridor {corridor.fragment} introuvable")

# Lister tous les corridors connus
for c in mgr.list_corridors():
    print(c.fragment, c.targets, c.logic)

# Naviguer un onglet vers un corridor
mgr.navigate_to_corridor("keep", "https://keep.google.com/")

# Nettoyer corridors orphelins (onglets fermés)
mgr.cleanup_orphaned()
```

## CLI

```bash
# Lister corridors
python scripts/corridor_manager.py list

# Vérifier corridor
python scripts/corridor_manager.py verify --fragment "#clawx-keep-kilo1"

# Naviguer onglet Keep vers corridor
python scripts/corridor_manager.py navigate --target keep --url "https://keep.google.com/"

# Créer corridor
python scripts/corridor_manager.py create --target keep --fragment "clawx-keep-kilo1"

# Nettoyer orphelins
python scripts/corridor_manager.py cleanup
```

## Garde-fou centralisé : `verify_tab_url_fragment()`

**Règle d'or** : **Aucun appel CDP ne doit être fait sans avoir vérifié le corridor.**

```python
def verify_tab_url_fragment(target_fragment: str) -> tuple[bool, dict | None]:
    """
    Vérifie qu'un onglet avec le fragment d'URL cible existe.
    Retourne (ok, tab_info).
    STOP si non conforme — aucun appel CDP ne doit être fait sans ce check.
    """
    tabs = get_cdp_tabs()
    for t in tabs:
        if target_fragment in t.get("url", ""):
            return True, t
    return False, None
```

Utilisé dans `cdp_gateway_kilo.py` avant chaque action : `claw_status`, `claw_screenshot`, `claw_wal_export`, `claw_replay`, `wal_post`.

## Intégration cdp_gateway_kilo.py

```python
from corridor_manager import CorridorManager

CORRIDOR_MANAGER = CorridorManager(
    cdp_host="127.0.0.1",
    cdp_port=9222,
    logic="bae6bd6aab4e9ecf"
)

CORRIDORS = {
    "gemini": "#clawx-dombridge-kilo1",
    "deepseek": "#clawx-dombridge-kilo1",
    "qwen": "#clawx-dombridge-kilo1",
    "keep": "#clawx-keep-kilo1",
    "sidekeep_solo": "#sidekeep-solo",
}
```

## Mapping Interface → Corridor

```python
INTERFACE_TO_CORRIDOR = {
    "gemini": "gemini",
    "deepseek": "deepseek",
    "qwen": "qwen",
    "keep": "keep",
}
```

## IntentHash

**0xSKILL_CDP_CORRIDOR_MANAGER_20261201**

## ADR de référence

- **ADR-2026-12-01-001-KEEP-CLAWX-HARMONIZATION** (architecture corridors)
- **Règle chromium-profile2-territory-respect** (isolated tabs)
- **Règle rule-dom-empiricism** (DOM validation avant sélecteurs)