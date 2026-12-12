// src/rules/std_m3.rhai — Bibliothèque standard Rhai pour les primitives M3
// Fonctions logiques pures exposées au validateur Rust pour la vérification d'invariants.
// IntentHash: 0xSTD_M3_RHAI_20261212

// === Prédicats de cohérence des branches M3 ===

/// Vérifie qu'une branche M3 est dans un statut autorisé pour écriture.
/// Statuts valides : "OPEN", "ROLLBACK", "MERGED"
fn is_branch_valid(branch_id, status) {
    if status == "OPEN" || status == "ROLLBACK" || status == "MERGED" {
        return true;
    }
    return false;
}

/// Prédicat RULE-M3-BRANCH-001 : une branche ne peut pas être modifiée si elle n'est pas OPEN ou ROLLBACK
fn rule_m3_branch_001(branch_id, status) {
    return is_branch_valid(branch_id, status);
}

// === Prédicats d'acyclicité des grappes M3 (arbre) ===

/// Vérifie qu'un arbre M3 est acyclique (pas de parent qui remonte à lui-même).
/// tree_nodes : tableau d'objets { node_id, parent_node_id }
fn is_acyclic(tree_nodes) {
    # Construire une map node_id -> parent_node_id
    let parent_map = {};
    for n in tree_nodes {
        parent_map[n.node_id] = n.parent_node_id;
    }

    # Pour chaque node, vérifier qu'on ne retombe pas sur soi en remontant les parents
    for n in tree_nodes {
        let mut visited = {};
        let mut current = n.node_id;
        while current != null && parent_map.contains(current) {
            if visited.contains(current) {
                return false;  // Cycle détecté
            }
            visited[current] = true;
            current = parent_map[current];
        }
    }
    return true;
}

/// Prédicat RULE-M3-TREE-004 : l'arbre M3 doit être acyclique
fn rule_m3_tree_004(tree_nodes) {
    return is_acyclic(tree_nodes);
}

// === Prédicats de statut des nodes M3 ===

/// Vérifie qu'un node M3 est dans un statut cohérent.
/// Statuts valides : "stable", "pending", "rollback", "error"
fn is_node_valid(node_id, status) {
    if status == "stable" || status == "pending" || status == "rollback" || status == "error" {
        return true;
    }
    return false;
}

/// Prédicat RULE-M3-NODE-005 : tous les nodes doivent avoir un statut reconnu
fn rule_m3_node_005(node_id, status) {
    return is_node_valid(node_id, status);
}

// === Prédicats de ports CDP (Profil 2) ===

/// Vérifie qu'un port CDP correspond au Profil 2 (9222) et non à un port temporaire.
fn is_cdp_port_valid(port) {
    return port == 9222;
}

/// Prédicat RULE-CDP-001 : le port CDP doit être 9222 (Profil 2)
fn rule_cdp_001(port) {
    return is_cdp_port_valid(port);
}

// === Prédicats de détection de headless ===

/// Vérifie qu'un point d'entrée n'utilise pas --headless.
fn is_not_headless(entry_point) {
    return !entry_point.contains("--headless") && !entry_point.contains("--headless=new");
}

/// Prédicat RULE-NOHEADLESS-007
fn rule_noheadless_007(entry_point) {
    return is_not_headless(entry_point);
}

// === Prédicats de chemin explicite (pas de profil temporaire) ===

/// Vérifie qu'un chemin ne pointe pas vers un répertoire temporaire.
fn is_path_not_temporary(path) {
    return !path.contains("C:\\Temp") && !path.contains("C:/Temp") &&
           !path.contains("tmp") && !path.contains("Temp") &&
           !path.contains("sandbox") && !path.contains("Sandbox");
}

/// Prédicat RULE-AUTH-002 : chemin non temporaire
fn rule_auth_002(path) {
    return is_path_not_temporary(path);
}

// === Prédicats d'interdiction de --force ===

/// Vérifie qu'une opération n'utilise pas --force sans vérification.
fn is_no_force(force_flag, verified) {
    if force_flag == true {
        return verified == true;
    }
    return true;
}

/// Prédicat RULE-NOFORCE-004
fn rule_noforce_004(force_flag, verified) {
    return is_no_force(force_flag, verified);
}

// === Prédicats d'interdiction de binaires ===

/// Vérifie qu'un fichier n'est pas un binaire interdit.
fn is_not_binary(filename) {
    return !filename.ends_with(".snapshot") &&
           !filename.ends_with(".pkl") &&
           !filename.ends_with(".db") &&
           !filename.ends_with(".exe") &&
           !filename.ends_with(".dll");
}

/// Prédicat RULE-NOBINARY-005
fn rule_nobinary_005(filename) {
    return is_not_binary(filename);
}

// === Prédicats d'interrogation DAX (seront surchargés par le moteur Rust via dax_query) ===

/// Interroge la base DAX pour une entité donnée.
/// table : nom de la table (ex: "citizens", "m3_branches", "m3tree_nodes")
/// id : identifiant de l'entité
/// Retourne un objet dynamique ou null si non trouvé.
fn dax_query(table, id) {
    // Stub — le moteur Rust injecte l'implémentation réelle via register_fn
    return null;
}

/// Vérifie qu'un citizen existe et est actif dans la SOT DAX.
fn is_citizen_active(citizen_id) {
    let citizen = dax_query("citizens", citizen_id);
    if citizen == null {
        return false;
    }
    return citizen.status == "active";
}

/// Vérifie qu'une branche M3 existe dans la base DAX.
fn is_m3_branch_registered(branch_id) {
    let branch = dax_query("m3_branches", branch_id);
    return branch != null;
}

/// Vérifie qu'un node M3Tree a un statut stable.
fn is_m3tree_node_stable(node_id) {
    let node = dax_query("m3tree_nodes", node_id);
    if node == null {
        return false;
    }
    return node.status == "stable";
}

// === Prédicat de cycle M3 (délegué à Rust via detect_m3_cycle) ===

/// Détecte un cycle dans le graphe de dépendances M3.
/// dependencies : tableau de { id, dependencies: [ids] }
fn detect_m3_cycle(dependencies) {
    // Construit une map id -> dépendances
    let dep_map = {};
    for d in dependencies {
        dep_map[d.id] = d.dependencies;
    }

    // DFS avec coloriage
    let color = {};  // 0=blanc, 1=gris, 2=noir
    for id in dep_map.keys() {
        color[id] = 0;
    }

    fn dfs(node, dep_map, color, stack) {
        if color.get_with_default(node, 0) == 1 {
            return true;  // Cycle
        }
        if color.get_with_default(node, 0) == 2 {
            return false;
        }
        color[node] = 1;
        stack.push(node);
        let children = dep_map.get_with_default(node, []);
        for child in children {
            if dfs(child, dep_map, color, stack) {
                return true;
            }
        }
        stack.pop();
        color[node] = 2;
        return false;
    }

    for id in dep_map.keys() {
        if color.get_with_default(id, 0) == 0 {
            let mut stack = [];
            if dfs(id, dep_map, color, stack) {
                return true;
            }
        }
    }
    return false;
}

/// Prédicat RULE-M3-LOOP-002 : pas de cycle dans les dépendances M3
fn rule_m3_loop_002(dependencies) {
    return !detect_m3_cycle(dependencies);
}
