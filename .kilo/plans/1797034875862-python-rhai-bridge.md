# Plan : Pont Python/Rhai — Extension de la preuve formelle aux daemons ENV2

**Fichier :** `.kilo/plans/1797034875862-python-rhai-bridge.md`
**Cible :** `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797034875862-python-rhai-bridge.md`

---

## Objectif

Créer un wrapper Python léger (`py_rhai_bridge.py`) qui expose les fonctions de `std_m3.rhai` aux daemons Python existants de ENV2, leur permettant d'interroger la logique de preuve Rhai (via `dax-rule-validator.exe`) sans réimplémenter la logique métier.

## Contexte

Le moteur Rhai est désormais opérationnel (`dax-rule-validator.exe`, `std_m3.rhai`, `dax_query()`), et le Hook VEX est implémenté sur `citizen-wazaa-rule-indexer`. Mais les autres daemons Python de ENV2 (M3_DRIVER, M3_TREE, M3_BRANCH, M3_LOOP, M3_SYNAPSE, etc.) ne peuvent pas encore interroger la logique M3 validée par Rhai. Ils doivent pouvoir demander : *"Est-ce que cette branche M3 est valide ?"* et recevoir une réponse prouvée.

## Décisions d'architecture

| Décision | Choix | Raison |
|----------|-------|--------|
| Mécanisme d'appel | `subprocess.run([dax-rule-validator.exe, ...])` | Réutilise le binaire existant, pas de duplication de logique |
| Format de requête | JSON sur stdin / JSON sur stdout | Simple, typé, facile à parser en Python |
| Format de réponse | JSON avec `passed`, `decision_log`, `hash_sha256`, `timestamp_utc` | Contrat de preuve cohérent avec le validateur |
| Emplacement du bridge | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-rule-validator\py_rhai_bridge.py` | Proche du binaire validateur |
| Sécurité | Read-only sur la base DAX, pas d'écriture côté bridge | Le bridge ne fait que interroger, jamais muter |

## Tâches d'implémentation

### T1 — Créer `py_rhai_bridge.py`
- Exposer une fonction `validate_invariant(rule_id: str, citizen_id: str, context: dict) -> dict`
- Appeler `dax-rule-validator.exe` avec les arguments appropriés
- Parser la sortie texte/JSON du validateur et retourner un résultat structuré
- Gérer les codes de sortie (0 = OK, 1 = violation, 2 = erreur système)
- Inclure `hash_sha256` et `timestamp_utc` dans le résultat pour traçabilité

### T2 — Créer une CLI d'interrogation
- `--rule <id>` : règle à valider
- `--citizen <id>` : citizen cible
- `--context <json>` : contexte JSON pour Rhai
- `--dax-db <path>` : chemin vers la base DAX
- `--rules-dir <path>` : dossier des règles `.rhai`
- Sortie JSON sur stdout

### T3 — Intégrer dans un daemon pilote (M3_DRIVER ou M3_TREE)
- Appeler le bridge avant toute opération critique
- Si `passed == False`, journaliser la décision et bloquer l'opération
- Produire une entrée dans l'audit chain / DAX `proofs` avec le hash du résultat

### T4 — Tests unitaires
- Test de succès (invariante respectée → `passed=True`)
- Test d'échec (invariante violée → `passed=False` avec `decision_log`)
- Test de validateur introuvable → erreur claire
- Test de timeout

## Livrables

1. `py_rhai_bridge.py` — wrapper Python du validateur
2. `py_rhai_bridge_cli.py` — CLI d'interrogation (ou intégré dans le même fichier)
3. Exemple d'intégration dans un daemon pilote (ex: M3_DRIVER)
4. Tests unitaires (4 cas minimum)

## Critères d'acceptation

- [ ] Un daemon Python peut interroger Rhai via le bridge et recevoir `passed=True/False`
- [ ] Le résultat inclut `decision_log`, `hash_sha256`, `timestamp_utc`
- [ ] Un invariant violé bloque l'opération du daemon
- [ ] Le validateur n'est pas modifié (réutilisation du binaire existant)

## Références

- Validateur : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax-rule-validator\target\release\dax-rule-validator.exe`
- Règles : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax-rule-validator\src\rules\`
- Base DAX : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db`
- Citizen pilote : `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\citizen-wazaa-rule-indexer\` (déjà intégré)

## Plan de basculement (last-match-wins)

Le mode BDCP reste actif. Le pont Python n'effectue aucune écriture réseau directe : il invoque le binaire Rust local qui lit la base DAX en read-only. Aucun basculement FREE n'est requis.

---

**Statut :** Prêt pour implémentation.
