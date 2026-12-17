#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-graph-engine.py — Moteur de graphe des pointeurs BDCP.

Construit et maintient le graphe de dépendances entre pointeurs, détecte
les cycles et les doublons, et fournit des métriques sur la structure
des pointeurs dans l'écosystème.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

GOVERNANCE_HUB = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")


class PointerGraphNode:
    """Nœud du graphe de pointeurs."""

    def __init__(self, pointer_id: str, target: str, repo: str):
        self.id = pointer_id
        self.target = target
        self.repo = repo
        self.children: list[str] = []  # IDs des pointeurs pointés
        self.parents: list[str] = []  # IDs des pointeurs pointant vers celui-ci


class PointerGraphEngine:
    """Moteur de graphe des pointeurs BDCP."""

    def __init__(self):
        self.nodes: dict[str, PointerGraphNode] = {}
        self.edges: list[tuple[str, str]] = []  # (source_id, target_id)

    def add_pointer(self, pointer_id: str, target: str, repo: str = "") -> None:
        """Ajoute un nœud de pointeur au graphe."""
        if pointer_id not in self.nodes:
            self.nodes[pointer_id] = PointerGraphNode(pointer_id, target, repo)

    def add_edge(self, source_id: str, target_id: str) -> None:
        """Ajoute une arête source -> cible dans le graphe."""
        if source_id not in self.nodes or target_id not in self.nodes:
            return
        self.nodes[source_id].children.append(target_id)
        self.nodes[target_id].parents.append(source_id)
        self.edges.append((source_id, target_id))

    def detect_cycles(self) -> list[list[str]]:
        """Détecte tous les cycles dans le graphe de pointeurs.

        Retourne une liste de cycles, chaque cycle étant une liste d'IDs de pointeurs.
        """
        cycles: list[list[str]] = []
        visited: set[str] = set()
        rec_stack: set[str] = set()

        def dfs(node_id: str, path: list[str]) -> None:
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            for child_id in self.nodes[node_id].children:
                if child_id not in visited:
                    dfs(child_id, path)
                elif child_id in rec_stack:
                    # Cycle trouvé
                    cycle_start = path.index(child_id)
                    cycle = path[cycle_start:]
                    cycles.append(cycle.copy())

            path.pop()
            rec_stack.remove(node_id)

        for node_id in self.nodes:
            if node_id not in visited:
                dfs(node_id, [])

        return cycles

    def detect_duplicate_targets(self) -> dict[str, list[str]]:
        """Détecte les doublons de cibles : plusieurs pointeurs vers la même cible.

        Retourne un dict {target: [ids des pointeurs]} pour les cibles dupliquées.
        """
        target_to_pointers: dict[str, list[str]] = {}
        for node_id, node in self.nodes.items():
            target_to_pointers.setdefault(node.target, []).append(node_id)

        return {target: ids for target, ids in target_to_pointers.items() if len(ids) > 1}

    def find_orphan_pointers(self) -> list[str]:
        """Trouve les pointeurs orphelins (sans parent)."""
        return [node_id for node_id, node in self.nodes.items() if not node.parents]

    def get_stats(self) -> dict[str, int]:
        """Retourne des statistiques sur le graphe."""
        return {
            "total_pointers": len(self.nodes),
            "total_edges": len(self.edges),
            "total_cycles": len(self.detect_cycles()),
            "total_duplicate_targets": len(self.detect_duplicate_targets()),
            "total_orphans": len(self.find_orphan_pointers()),
        }


if __name__ == "__main__":
    import json

    engine = PointerGraphEngine()
    # Exemple d'utilisation
    engine.add_pointer("ptr-001", "ADR-001", "GOVERNANCE-HUB")
    engine.add_pointer("ptr-002", "ADR-002", "GOVERNANCE-HUB")
    engine.add_edge("ptr-001", "ptr-002")

    print(json.dumps(engine.get_stats(), ensure_ascii=False, indent=2))
