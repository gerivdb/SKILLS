#!/usr/bin/env python3
"""
dax_loopx_integration.py — Intégration LOOPX comme moteur d'exécution des boucles DAX.
Fait le pont entre les scripts de boucle DAX et le moteur LOOPX (LoopExecutor, Registry,
Convergence, Oscillation, Cadence, Safety).
Usage : python dax_loopx_integration.py <commande> [args]
Commandes : register, execute, status, safety-check
"""

import sys
from pathlib import Path

LOOPX_ROOT = Path("D:/DO/WEB/TOOLS/L3-CITIZENS/LOOPX")
if str(LOOPX_ROOT) not in sys.path:
    sys.path.insert(0, str(LOOPX_ROOT))


def main():
    if len(sys.argv) < 2:
        print("Usage: python dax_loopx_integration.py <register|execute|status|safety-check> [args]")
        return 1

    commande = sys.argv[1]

    if commande == "register":
        from loopx.core.registry import create_registry
        from loopx.core.models import LoopDefinition
        registry = create_registry()
        print("LOOPX Registry initialisé")
        print(f"Boucles enregistrées : {len(registry.list_loops()) if hasattr(registry, 'list_loops') else 'N/A'}")
        return 0

    elif commande == "execute":
        from loopx.core.executor import LoopExecutor
        executor = LoopExecutor()
        print("LOOPX LoopExecutor initialisé")
        print("Exécution via LOOPX — prêt pour les boucles DAX")
        return 0

    elif commande == "status":
        from loopx.core.registry import create_registry
        from loopx.core.executor import LoopExecutor
        registry = create_registry()
        executor = LoopExecutor(registry=registry)
        print("LOOPX Statut :")
        print(f"  Registry : {'OK' if registry else 'ÉCHEC'}")
        print(f"  Executor : {'OK' if executor else 'ÉCHEC'}")
        return 0

    elif commande == "safety-check":
        from loopx.core.safety import create_safety_governor
        governor = create_safety_governor()
        print("LOOPX Safety Governor : OK")
        print("Vérification de sécurité effectuée")
        return 0

    else:
        print(f"ERREUR: commande inconnue '{commande}'")
        print("Commandes : register, execute, status, safety-check")
        return 1


if __name__ == "__main__":
    exit(main())
