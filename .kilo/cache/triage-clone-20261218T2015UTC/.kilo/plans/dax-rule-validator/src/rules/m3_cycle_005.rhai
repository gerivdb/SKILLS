// src/rules/m3_cycle_005.rhai — Règle RULE-M3-CYCLE-005
// Coupe-circuit anti-boucle infinie : détection de cycle (DFS coloriage)
// sur les dépendances M3 avant toute traversée (SPEC-07).
//
// Delegue a la fonction Rust native `rust_is_acyclic` enregistre dans le moteur.
// Le graphe des dependances M3 est fourni via ctx.m3_graph (tableau de [id, dependances]).
rust_is_acyclic(ctx.m3_graph)
