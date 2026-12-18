# Schéma réel DAX — documentation générée T-29

Généré : 2026-12-18T19:57:28Z
Source : D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db.copy-travail-20261218T2020Z (copie lecture-seule, originale inchangée)
Nombre de tables : 97

## Écart avec documentation existante
Aucune documentation de référence DAX trouvée comme source de vérité ; ce document est établi par lecture directe du schéma de la base de compétences.

## Tables et colonnes

### Dim_AutoDesign (lignes: 5)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| autodesign_id | TEXT | 0 | None | 1 |
| source_concept | TEXT | 1 | None | 0 |
| source_concept_hash | TEXT | 0 | None | 0 |
| generated_design_name | TEXT | 0 | None | 0 |
| generated_design_id | TEXT | 0 | None | 0 |
| generation_method | TEXT | 0 | None | 0 |
| confidence_score | REAL | 0 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| wal_seal | TEXT | 0 | '0x243' | 0 |
| created_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'proposed' | 0 |

### Dim_Design (lignes: 104)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| design_id | TEXT | 0 | None | 1 |
| design_name | TEXT | 1 | None | 0 |
| design_type | TEXT | 0 | 'design' | 0 |
| version | TEXT | 0 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| profile | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| path | TEXT | 0 | None | 0 |
| source_file | TEXT | 0 | None | 0 |
| stratum | TEXT | 0 | 'L0-CANON' | 0 |
| repo | TEXT | 0 | 'gerivdb/unified-design' | 0 |
| consumers | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_DesignCitizenLink (lignes: 24)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| link_id | TEXT | 0 | None | 1 |
| design_id | TEXT | 1 | None | 0 |
| design_name | TEXT | 1 | None | 0 |
| citizen_name | TEXT | 1 | None | 0 |
| citizen_status | TEXT | 0 | None | 0 |
| link_type | TEXT | 0 | 'implements' | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| proof_wal_seal | TEXT | 0 | '0x243' | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_DesignCitizenSkillLink (lignes: 24)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| link_id | TEXT | 0 | None | 1 |
| design_id | TEXT | 1 | None | 0 |
| design_name | TEXT | 1 | None | 0 |
| citizen_name | TEXT | 1 | None | 0 |
| skill_name | TEXT | 0 | None | 0 |
| link_type | TEXT | 0 | 'implements_via' | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| proof_wal_seal | TEXT | 0 | '0x243' | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_DesignImplementation (lignes: 104)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| impl_id | TEXT | 0 | None | 1 |
| design_id | TEXT | 1 | None | 0 |
| engineering_id | TEXT | 0 | None | 0 |
| skill_name | TEXT | 0 | None | 0 |
| citizen_name | TEXT | 0 | None | 0 |
| implementation_type | TEXT | 0 | None | 0 |
| code_path | TEXT | 0 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| wal_seal | TEXT | 0 | '0x243' | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_Engineering (lignes: 388)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| engineering_id | TEXT | 0 | None | 1 |
| engineering_name | TEXT | 1 | None | 0 |
| engineering_type | TEXT | 1 | None | 0 |
| version | TEXT | 0 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| path | TEXT | 0 | None | 0 |
| source_file | TEXT | 0 | None | 0 |
| stratum | TEXT | 0 | 'L0-CANON' | 0 |
| repo | TEXT | 0 | 'gerivdb/unified-design' | 0 |
| is_executable | INTEGER | 0 | 0 | 0 |
| has_intent_hash | INTEGER | 0 | 0 | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_M3Branch (lignes: 3)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| branch_id | TEXT | 0 | None | 1 |
| tree_id | TEXT | 0 | None | 0 |
| branch_type | TEXT | 0 | None | 0 |
| target_id | TEXT | 0 | None | 0 |
| url | TEXT | 0 | None | 0 |
| platform | TEXT | 0 | None | 0 |
| contexte | TEXT | 0 | None | 0 |
| statut | TEXT | 0 | None | 0 |
| ancrage | TEXT | 0 | None | 0 |
| memoire_persistante | INTEGER | 0 | 0 | 0 |
| vision_commits | INTEGER | 0 | 0 | 0 |
| toggle_priority | INTEGER | 0 | 0 | 0 |
| dernier_tour_index | INTEGER | 0 | NULL | 0 |
| dernier_tour_id | TEXT | 0 | NULL | 0 |
| dernier_wal_seal | TEXT | 0 | NULL | 0 |
| dernier_hash_sha256 | TEXT | 0 | NULL | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_M3LoopExecution (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| exec_id | TEXT | 0 | None | 1 |
| loop_id | TEXT | 1 | None | 0 |
| loop_type | TEXT | 0 | None | 0 |
| sequence | TEXT | 0 | None | 0 |
| execution_start_utc | TEXT | 0 | None | 0 |
| execution_end_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| branches_processed | TEXT | 0 | None | 0 |
| synapses_count | INTEGER | 0 | None | 0 |
| wal_seal | TEXT | 0 | '0x243' | 0 |
| proof_hash | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### Dim_M3LoopPlan (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| plan_id | TEXT | 0 | None | 1 |
| loop_id | TEXT | 1 | None | 0 |
| loop_type | TEXT | 0 | None | 0 |
| sequence | TEXT | 0 | None | 0 |
| planned_start_utc | TEXT | 0 | None | 0 |
| planned_end_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'planned' | 0 |
| trigger_type | TEXT | 0 | 'manual' | 0 |
| cron_expression | TEXT | 0 | None | 0 |
| max_executions | INTEGER | 0 | 1 | 0 |
| executions_done | INTEGER | 0 | 0 | 0 |
| wal_seal | TEXT | 0 | '0x243' | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_M3Loops (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| loop_id | TEXT | 0 | None | 1 |
| loop_type | TEXT | 0 | None | 0 |
| sequence | TEXT | 0 | None | 0 |
| current_position | INTEGER | 0 | 0 | 0 |
| synapses | TEXT | 0 | None | 0 |
| wal_seal | TEXT | 0 | '0x243' | 0 |
| loopx_registry | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_M3Tree (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| tree_id | TEXT | 0 | None | 1 |
| root_node_id | TEXT | 0 | None | 0 |
| stratum | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |
| cycle_detected | INTEGER | 0 | 0 | 0 |
| wal_hash | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### Dim_Service_Playground (lignes: 6)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| ServiceKey | TEXT | 0 | None | 1 |
| ServiceName | TEXT | 1 | None | 0 |
| ServiceType | TEXT | 0 | 'playground' | 0 |
| PermanentFree | INTEGER | 0 | 0 | 0 |
| CardRequired | INTEGER | 0 | 0 | 0 |
| AutoBillingRisk | INTEGER | 0 | 0 | 0 |
| Quota_RPM | INTEGER | 0 | 0 | 0 |
| Quota_TPM | INTEGER | 0 | 0 | 0 |
| Notes | TEXT | 0 | None | 0 |
| Created_At_UTC | TEXT | 1 | None | 0 |
| Updated_At_UTC | TEXT | 1 | None | 0 |

### Fact_InputOutput_Rate (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| Rate_Key | TEXT | 0 | None | 1 |
| ServiceKey | TEXT | 1 | None | 0 |
| Input_Tokens_Count | INTEGER | 0 | 0 | 0 |
| Output_Tokens_Count | INTEGER | 0 | 0 | 0 |
| Request_Count | INTEGER | 0 | 0 | 0 |
| Error_429_Count | INTEGER | 0 | 0 | 0 |
| Latency_Ms | INTEGER | 0 | 0 | 0 |
| Measured_At_UTC | TEXT | 1 | None | 0 |

### Fact_Prefix_Hash (lignes: 11)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| Prefix_Hash_Key | TEXT | 0 | None | 1 |
| ServiceKey | TEXT | 1 | None | 0 |
| SessionId | TEXT | 1 | None | 0 |
| PrefixHash_SHA256 | TEXT | 1 | None | 0 |
| PrefixLength_Tokens | INTEGER | 1 | None | 0 |
| IsByteIdentical | INTEGER | 1 | 1 | 0 |
| FirstDivergentTokenPosition | INTEGER | 0 | None | 0 |
| Measured_At_UTC | TEXT | 1 | None | 0 |

### Fact_Quota_Lock (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| Lock_Key | TEXT | 0 | None | 1 |
| ServiceKey | TEXT | 1 | None | 0 |
| Lock_Type | TEXT | 1 | None | 0 |
| Locked_At_UTC | TEXT | 1 | None | 0 |
| Lock_Until_UTC | TEXT | 0 | None | 0 |
| Reason | TEXT | 0 | None | 0 |
| Locked_By | TEXT | 0 | None | 0 |

### artefact_inventory (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| artefact_id | TEXT | 1 | None | 0 |
| is_executable | INTEGER | 0 | 0 | 0 |
| path | TEXT | 1 | None | 0 |
| last_audit | TEXT | 1 | None | 0 |

### ax_causality_chain (lignes: 145)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| chain_id | VARCHAR | 0 | None | 1 |
| source_db_path | VARCHAR | 0 | None | 0 |
| target_db_path | VARCHAR | 0 | None | 0 |
| intent_hash | VARCHAR | 0 | None | 0 |
| operation | VARCHAR | 0 | None | 0 |
| timestamp_utc | TEXT | 0 | None | 0 |
| wal_seal | VARCHAR | 0 | '0x243' | 0 |

### ax_conversation_shards (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| shard_id | VARCHAR | 0 | None | 1 |
| convo_id | VARCHAR | 0 | None | 0 |
| source_db_path | VARCHAR | 0 | None | 0 |
| source_db_type | VARCHAR | 0 | 'sqlite' | 0 |
| timestamp | TIMESTAMP | 0 | None | 0 |
| participant | VARCHAR | 0 | None | 0 |
| intent_hash | VARCHAR | 0 | None | 0 |
| wal_seal | VARCHAR | 0 | '0x243' | 0 |
| status | VARCHAR | 0 | 'active' | 0 |
| last_synced_utc | TEXT | 0 | None | 0 |

### ax_conversation_turns (lignes: 93)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| turn_id | VARCHAR | 0 | None | 1 |
| shard_id | VARCHAR | 0 | None | 0 |
| turn_index | INTEGER | 0 | None | 0 |
| role | VARCHAR | 0 | None | 0 |
| content | TEXT | 0 | None | 0 |
| intent_hash | VARCHAR | 0 | None | 0 |
| source_db_path | VARCHAR | 0 | None | 0 |
| wal_seal | VARCHAR | 0 | None | 0 |
| proof_hash | VARCHAR | 0 | None | 0 |
| chain_id | VARCHAR | 0 | None | 0 |
| timestamp_utc | TEXT | 0 | None | 0 |

### ax_universal_db (lignes: 41)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| db_id | VARCHAR | 0 | None | 1 |
| db_path | VARCHAR | 1 | None | 0 |
| db_type | VARCHAR | 1 | 'sqlite' | 0 |
| stratum | VARCHAR | 1 | '' | 0 |
| repo_name | VARCHAR | 1 | '' | 0 |
| table_count | INTEGER | 0 | 0 | 0 |
| row_count_total | BIGINT | 0 | 0 | 0 |
| last_scanned_utc | TEXT | 0 | None | 0 |
| sha256_hash | VARCHAR | 0 | None | 0 |
| is_canonical | INTEGER | 0 | 0 | 0 |
| causality_chain | VARCHAR | 0 | None | 0 |
| status | VARCHAR | 0 | 'active' | 0 |
| created_utc | TEXT | 1 | None | 0 |

### causal_effects (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| effect_id | TEXT | 0 | None | 1 |
| effect_entity | TEXT | 1 | None | 0 |
| effect_type | TEXT | 1 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| output_artifact | TEXT | 0 | None | 0 |
| result_code | INTEGER | 0 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |

### causal_events (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| event_id | TEXT | 0 | None | 1 |
| cause_entity | TEXT | 1 | None | 0 |
| cause_type | TEXT | 1 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| input_artifact | TEXT | 0 | None | 0 |
| context_json | TEXT | 0 | None | 0 |
| deterministic | INTEGER | 0 | 1 | 0 |
| shard_id | TEXT | 0 | None | 0 |

### causal_links (lignes: 6)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| link_id | TEXT | 0 | None | 1 |
| cause_event_id | TEXT | 1 | None | 0 |
| effect_event_id | TEXT | 1 | None | 0 |
| link_type | TEXT | 1 | None | 0 |
| strength | REAL | 0 | 1.0 | 0 |
| confidence | REAL | 0 | 1.0 | 0 |
| deterministic | INTEGER | 0 | 1 | 0 |
| talex_trace_id | TEXT | 0 | None | 0 |
| curx_validation_id | TEXT | 0 | None | 0 |
| timx_signal_id | TEXT | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |

### causal_neural_links (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| link_id | TEXT | 0 | None | 1 |
| cause_event_id | TEXT | 1 | None | 0 |
| neuron_id | TEXT | 1 | None | 0 |
| influence_strength | REAL | 0 | 1.0 | 0 |
| created_utc | TEXT | 0 | None | 0 |

### chat_citizens (lignes: 2)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| chat_id | TEXT | 0 | None | 1 |
| name | TEXT | 1 | None | 0 |
| environment | TEXT | 1 | None | 0 |
| channel_type | TEXT | 1 | None | 0 |
| channel_endpoint | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'inactive' | 0 |
| last_seen_utc | TEXT | 0 | None | 0 |
| last_ack_utc | TEXT | 0 | None | 0 |
| last_ack_token | TEXT | 0 | None | 0 |
| auto_start | INTEGER | 0 | 0 | 0 |
| window_visible | INTEGER | 0 | 0 | 0 |
| hitl_required | INTEGER | 0 | 0 | 0 |
| semantic_clusters | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### citizens (lignes: 243)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| name | TEXT | 0 | None | 1 |
| command | TEXT | 0 | None | 0 |
| working_dir | TEXT | 0 | None | 0 |
| auto_start | INTEGER | 0 | 0 | 0 |
| restart_policy | TEXT | 0 | None | 0 |
| lock_file | TEXT | 0 | None | 0 |
| log_file | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'inactive' | 0 |
| vex_resident | INTEGER | 0 | 0 | 0 |
| vex_config_json | TEXT | 0 | None | 0 |

### conversation_continuity (lignes: 2)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| conversation_id | TEXT | 0 | None | 1 |
| source_env | TEXT | 1 | None | 0 |
| target_env | TEXT | 1 | None | 0 |
| source_chat_id | TEXT | 0 | None | 0 |
| target_chat_id | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'pending' | 0 |
| message_token | TEXT | 1 | None | 0 |
| ack_token | TEXT | 0 | None | 0 |
| sent_at_utc | TEXT | 0 | None | 0 |
| answered_at_utc | TEXT | 0 | None | 0 |
| response_hash | TEXT | 0 | None | 0 |
| consumed_by | TEXT | 0 | None | 0 |
| consumed_at_utc | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### ctulu_inventory (lignes: 2)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| item_name | TEXT | 1 | None | 0 |
| item_type | TEXT | 1 | None | 0 |
| path | TEXT | 1 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| size_bytes | INTEGER | 0 | None | 0 |
| last_modified_utc | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'active' | 0 |

### curx_validations (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| validation_id | TEXT | 0 | None | 1 |
| trace_id | TEXT | 1 | None | 0 |
| fragility_level | INTEGER | 0 | None | 0 |
| causal_accuracy | REAL | 0 | None | 0 |
| determinism_score | REAL | 0 | None | 0 |
| validation_method | TEXT | 0 | None | 0 |
| validated_utc | TEXT | 1 | None | 0 |
| validator_entity | TEXT | 0 | None | 0 |

### dax_entities_unified (lignes: 296)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| entity_id | VARCHAR | 0 | None | 1 |
| name | VARCHAR | 1 | None | 0 |
| entity_type | VARCHAR | 1 | None | 0 |
| stratum | VARCHAR | 1 | '' | 0 |
| version | VARCHAR | 1 | '1.0.0' | 0 |
| intent_hash | VARCHAR | 0 | '' | 0 |
| status | VARCHAR | 1 | 'active' | 0 |
| description | TEXT | 0 | None | 0 |
| source_repo | VARCHAR | 1 | '' | 0 |
| local_path | VARCHAR | 0 | '' | 0 |
| triggers | TEXT | 0 | '[]' | 0 |
| domain | VARCHAR | 0 | '' | 0 |
| phi_weight | REAL | 0 | 0.0 | 0 |
| author | VARCHAR | 0 | 'gerivdb' | 0 |
| license | VARCHAR | 0 | 'MIT' | 0 |
| created_utc | TEXT | 0 | '' | 0 |
| updated_utc | TEXT | 0 | '' | 0 |
| entry_hash | VARCHAR | 1 | '' | 0 |
| source_file | VARCHAR | 1 | '' | 0 |
| unified_at_utc | TEXT | 1 | None | 0 |
| wal_seal | VARCHAR | 0 | '0x243' | 0 |

### design_audits (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| design_path | TEXT | 1 | None | 0 |
| has_contract | TEXT | 1 | None | 0 |
| has_boot_verified | TEXT | 1 | None | 0 |
| audit_date | TEXT | 1 | None | 0 |
| details | TEXT | 1 | None | 0 |

### design_implements (lignes: 104)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| design_name | TEXT | 1 | None | 0 |
| implemented_by | TEXT | 1 | None | 0 |
| implementation_type | TEXT | 1 | None | 0 |
| spec_hash | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### devtools_inventory (lignes: 83)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| item_name | TEXT | 1 | None | 0 |
| item_type | TEXT | 1 | None | 0 |
| path | TEXT | 1 | None | 0 |
| stratum | TEXT | 0 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| size_bytes | INTEGER | 0 | None | 0 |
| last_modified_utc | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'active' | 0 |

### dom_noise_index (lignes: 3)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| selector_id | TEXT | 0 | None | 1 |
| selector_expression | TEXT | 1 | None | 0 |
| noise_score | REAL | 0 | None | 0 |
| failure_rate | REAL | 0 | None | 0 |
| drift_count | INTEGER | 0 | 0 | 0 |
| last_success_utc | TEXT | 0 | None | 0 |
| last_failure_utc | TEXT | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |
| updated_utc | TEXT | 1 | None | 0 |

### dom_procedure_link (lignes: 3)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| selector_id | TEXT | 1 | None | 1 |
| step_id | TEXT | 1 | None | 2 |
| usage_count | INTEGER | 0 | 0 | 0 |
| success_rate | REAL | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |
| updated_utc | TEXT | 1 | None | 0 |

### dom_signal_map (lignes: 3)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| selector_id | TEXT | 0 | None | 1 |
| signal_score | REAL | 0 | None | 0 |
| column_id | TEXT | 0 | None | 0 |
| row_id | TEXT | 0 | None | 0 |
| verified | INTEGER | 1 | 0 | 0 |
| created_utc | TEXT | 1 | None | 0 |

### end_to_end_traces (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| trace_id | TEXT | 0 | None | 1 |
| pipeline_name | TEXT | 1 | None | 0 |
| start_utc | TEXT | 1 | None | 0 |
| end_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| entities_involved | TEXT | 0 | None | 0 |

### entities (lignes: 1123)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| name | TEXT | 0 | None | 1 |
| entity_type | TEXT | 1 | None | 0 |
| stratum | TEXT | 1 | None | 0 |
| shard_id | TEXT | 0 | None | 0 |
| version | TEXT | 0 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'draft' | 0 |
| frontmatter_hash | TEXT | 0 | None | 0 |
| last_validated_utc | TEXT | 0 | None | 0 |
| utility_score | INTEGER | 0 | 0 | 0 |
| description | TEXT | 0 | None | 0 |
| source_repo | TEXT | 0 | None | 0 |
| local_path | TEXT | 0 | None | 0 |
| remote_url | TEXT | 0 | None | 0 |
| is_canonical | INTEGER | 0 | 1 | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |
| triggers | TEXT | 0 | '' | 0 |
| anti_triggers | TEXT | 0 | '' | 0 |

### entity_affiliations (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| group_name | TEXT | 1 | None | 0 |
| group_type | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### entity_audits (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| auditor | TEXT | 0 | None | 0 |
| audit_type | TEXT | 0 | None | 0 |
| findings | TEXT | 0 | None | 0 |
| remediation_status | TEXT | 0 | None | 0 |
| audit_utc | TEXT | 0 | None | 0 |

### entity_boots (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| boot_verified | INTEGER | 1 | 0 | 0 |
| healthcheck_status | INTEGER | 0 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |

### entity_component (lignes: 4)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| composant | TEXT | 1 | None | 0 |
| m_i | REAL | 0 | None | 0 |
| refs_file | TEXT | 1 | None | 0 |
| hash_sha256 | TEXT | 1 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |

### entity_equivalences (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_a | TEXT | 1 | None | 0 |
| entity_b | TEXT | 1 | None | 0 |
| equivalence_type | TEXT | 0 | None | 0 |
| confidence_score | REAL | 0 | None | 0 |
| verified_utc | TEXT | 0 | None | 0 |

### entity_errors (lignes: 2)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| error_type | TEXT | 0 | None | 0 |
| error_message | TEXT | 0 | None | 0 |
| stack_trace | TEXT | 0 | None | 0 |
| occurrence_utc | TEXT | 0 | None | 0 |
| resolved_utc | TEXT | 0 | None | 0 |
| fix_entity | TEXT | 0 | None | 0 |

### entity_flows (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| flow_name | TEXT | 1 | None | 0 |
| source_entity | TEXT | 1 | None | 0 |
| target_entity | TEXT | 1 | None | 0 |
| transport_type | TEXT | 0 | None | 0 |
| latency_s | REAL | 0 | None | 0 |
| success_rate | REAL | 0 | None | 0 |
| last_verified_utc | TEXT | 0 | None | 0 |

### entity_history (lignes: 505)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| entity_type | TEXT | 1 | None | 0 |
| action | TEXT | 1 | None | 0 |
| actor | TEXT | 0 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| previous_hash | TEXT | 0 | None | 0 |
| current_hash | TEXT | 0 | None | 0 |
| details | TEXT | 0 | None | 0 |

### entity_lineage (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| child_entity | TEXT | 1 | None | 0 |
| parent_entity | TEXT | 1 | None | 0 |
| lineage_type | TEXT | 0 | None | 0 |
| divergence_utc | TEXT | 0 | None | 0 |

### entity_location (lignes: 2462)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| absolute_path | TEXT | 0 | None | 0 |
| mount_point | TEXT | 0 | None | 0 |
| is_local | INTEGER | 0 | 1 | 0 |
| is_remote | INTEGER | 0 | 0 | 0 |
| last_seen_utc | TEXT | 0 | None | 0 |

### entity_provenance (lignes: 2306)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| repo_source | TEXT | 0 | None | 0 |
| commit_sha | TEXT | 0 | None | 0 |
| branch | TEXT | 0 | None | 0 |
| tag | TEXT | 0 | None | 0 |
| cloned_from | TEXT | 0 | None | 0 |
| forked_from | TEXT | 0 | None | 0 |
| import_date | TEXT | 0 | None | 0 |
| last_verified_utc | TEXT | 0 | None | 0 |

### entity_regressions (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| introduced_in_commit | TEXT | 0 | None | 0 |
| fixed_in_commit | TEXT | 0 | None | 0 |
| test_case | TEXT | 0 | None | 0 |
| severity | TEXT | 0 | None | 0 |

### entity_relations (lignes: 98)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_a | TEXT | 1 | None | 0 |
| entity_b | TEXT | 1 | None | 0 |
| relationship | TEXT | 1 | None | 0 |
| weight | INTEGER | 0 | 1 | 0 |
| affinity_score | INTEGER | 0 | 0 | 0 |
| stratum_a | TEXT | 0 | None | 0 |
| stratum_b | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### entity_similarities (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_a | TEXT | 1 | None | 0 |
| entity_b | TEXT | 1 | None | 0 |
| similarity_metric | TEXT | 0 | None | 0 |
| score | REAL | 0 | None | 0 |
| computed_utc | TEXT | 0 | None | 0 |

### entity_usage_log (lignes: 20)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| entity_type | TEXT | 1 | None | 0 |
| shard_id | TEXT | 0 | None | 0 |
| result | TEXT | 0 | None | 0 |
| exit_code | INTEGER | 0 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| files_modified | TEXT | 0 | None | 0 |
| timestamp_utc | TEXT | 0 | None | 0 |

### errors (lignes: 10)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| error_id | TEXT | 0 | None | 1 |
| code | TEXT | 1 | None | 0 |
| message | TEXT | 0 | None | 0 |
| context | TEXT | 0 | None | 0 |
| resolution | TEXT | 0 | None | 0 |
| occurrence_utc | TEXT | 0 | None | 0 |
| resolved_utc | TEXT | 0 | None | 0 |

### extensions_m3 (lignes: 5)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | TEXT | 0 | None | 1 |
| name | TEXT | 1 | None | 0 |
| provider | TEXT | 1 | None | 0 |
| version | TEXT | 1 | None | 0 |
| stratum | TEXT | 0 | None | 0 |
| layer | TEXT | 0 | None | 0 |
| m3_contract | TEXT | 0 | None | 0 |
| wal_hash | TEXT | 0 | None | 0 |
| statut | TEXT | 0 | None | 0 |
| cdp_target_url | TEXT | 0 | None | 0 |
| cdp_port | INTEGER | 0 | None | 0 |
| local_path | TEXT | 0 | None | 0 |
| parent_repo | TEXT | 0 | None | 0 |
| manifest_version | INTEGER | 0 | None | 0 |
| authentification_requise | INTEGER | 0 | None | 0 |
| type_auth | TEXT | 0 | None | 0 |
| cycle_detecte | INTEGER | 0 | None | 0 |
| algo_cycle | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### fractal_links (lignes: 3)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| parent_row_id | TEXT | 1 | None | 1 |
| child_row_id | TEXT | 1 | None | 2 |
| scale_factor | REAL | 0 | None | 0 |
| relation_type | TEXT | 1 | None | 3 |
| created_utc | TEXT | 1 | None | 0 |

### geometric_directive (lignes: 7)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| repo | TEXT | 1 | None | 0 |
| entity_name | TEXT | 1 | None | 0 |
| action | TEXT | 1 | None | 0 |
| declenchant | TEXT | 1 | None | 0 |
| statut | TEXT | 1 | 'en_attente' | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| hash_sha256 | TEXT | 1 | None | 0 |
| details | TEXT | 0 | None | 0 |

### geometric_state (lignes: 4)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| repo | TEXT | 1 | None | 0 |
| entity_name | TEXT | 1 | None | 0 |
| masse | REAL | 1 | None | 0 |
| seuil | REAL | 1 | None | 0 |
| classification | TEXT | 1 | None | 0 |
| hash_sha256_etat | TEXT | 1 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| details | TEXT | 0 | None | 0 |

### git_commits (lignes: 34)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| commit_hash | TEXT | 0 | None | 1 |
| repo_name | TEXT | 1 | None | 0 |
| repo_path | TEXT | 1 | None | 0 |
| message | TEXT | 1 | None | 0 |
| author | TEXT | 0 | None | 0 |
| commit_date | TEXT | 0 | None | 0 |
| files_modified | TEXT | 0 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |

### git_proofs (lignes: 2308)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| repo | TEXT | 1 | None | 0 |
| branch | TEXT | 1 | None | 0 |
| action | TEXT | 1 | None | 0 |
| sha256 | TEXT | 1 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| skill | TEXT | 0 | None | 0 |
| citizen | TEXT | 0 | None | 0 |
| status | TEXT | 1 | 'ok' | 0 |
| details | TEXT | 0 | None | 0 |
| proof_id | INTEGER | 0 | None | 0 |

### harness_components (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| component_id | TEXT | 0 | None | 1 |
| component_type | TEXT | 0 | None | 0 |
| target_entity | TEXT | 1 | None | 0 |
| config_json | TEXT | 0 | None | 0 |

### invariant_check (lignes: 4)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| action | TEXT | 1 | None | 0 |
| invariant_name | TEXT | 1 | None | 0 |
| attendu | TEXT | 0 | None | 0 |
| reporte | TEXT | 0 | None | 0 |
| valide | INTEGER | 1 | 0 | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |

### latent_columns (lignes: 5)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| column_id | TEXT | 0 | None | 1 |
| column_name | TEXT | 1 | None | 0 |
| column_type | TEXT | 1 | None | 0 |
| fuzzy_weight | REAL | 0 | None | 0 |
| repo_responsable | TEXT | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |

### latent_rows (lignes: 10)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| row_id | TEXT | 0 | None | 1 |
| step_id | TEXT | 1 | None | 0 |
| column_id | TEXT | 1 | None | 0 |
| value | TEXT | 0 | None | 0 |
| confidence | REAL | 0 | None | 0 |
| proof_hash | TEXT | 0 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |

### latent_schema_versions (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| schema_version | TEXT | 0 | None | 1 |
| intent_hash | TEXT | 1 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |
| schema_hash_sha256 | TEXT | 1 | None | 0 |
| description | TEXT | 0 | None | 0 |

### latent_steps (lignes: 6)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| step_id | TEXT | 0 | None | 1 |
| step_ordinal | INTEGER | 1 | None | 0 |
| step_label | TEXT | 1 | None | 0 |
| domain | TEXT | 1 | None | 0 |
| fuzzy_source | TEXT | 0 | None | 0 |
| discrete_target | TEXT | 0 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| hash_sha256 | TEXT | 1 | None | 0 |

### loopx_routines (lignes: 137)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| routine_id | TEXT | 0 | None | 1 |
| routine_name | TEXT | 1 | None | 0 |
| cron_expression | TEXT | 0 | None | 0 |
| trigger_type | TEXT | 0 | None | 0 |
| target_schema_id | TEXT | 0 | None | 0 |
| is_active | INTEGER | 0 | 1 | 0 |
| last_execution_utc | TEXT | 0 | None | 0 |
| next_execution_utc | TEXT | 0 | None | 0 |

### m3_branches (lignes: 197)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| branch_id | TEXT | 0 | None | 1 |
| tree_id | TEXT | 1 | None | 0 |
| branch_type | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| merged_utc | TEXT | 0 | None | 0 |
| merged_into | TEXT | 0 | None | 0 |

### m3_synapses (lignes: 23)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | TEXT | 0 | None | 1 |
| source_provider | TEXT | 1 | None | 0 |
| target_provider | TEXT | 1 | None | 0 |
| contract_type | TEXT | 1 | None | 0 |
| status | TEXT | 1 | 'actif' | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |

### m3tree_nodes (lignes: 66)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| node_id | TEXT | 0 | None | 1 |
| node_type | TEXT | 0 | None | 0 |
| stratum | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| parent_node_id | TEXT | 0 | None | 0 |
| resource_type | TEXT | 0 | None | 0 |
| wal_hash | TEXT | 0 | None | 0 |

### m3tree_trees (lignes: 4)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| tree_id | TEXT | 0 | None | 1 |
| root_node_id | TEXT | 0 | None | 0 |
| stratum | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |
| cycle_detected | INTEGER | 0 | 0 | 0 |
| wal_hash | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### mcp_servers (lignes: 10)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| server_name | TEXT | 0 | None | 1 |
| backend_type | TEXT | 1 | None | 0 |
| command | TEXT | 0 | None | 0 |
| url | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'inactif' | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| last_validated_utc | TEXT | 0 | None | 0 |
| source_file | TEXT | 0 | None | 0 |
| capabilities | TEXT | 0 | None | 0 |
| last_seen_utc | TEXT | 0 | None | 0 |

### neural_entities (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| neuron_id | TEXT | 0 | None | 1 |
| schema_id | TEXT | 1 | None | 0 |
| neuron_type | TEXT | 0 | None | 0 |
| layer_index | INTEGER | 0 | None | 0 |
| activation_function | TEXT | 0 | None | 0 |
| weight | REAL | 0 | None | 0 |
| bias | REAL | 0 | None | 0 |

### neural_schemas (lignes: 3)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| schema_id | TEXT | 0 | None | 1 |
| schema_name | TEXT | 1 | None | 0 |
| schema_type | TEXT | 1 | None | 0 |
| description | TEXT | 0 | None | 0 |
| stratum | TEXT | 0 | None | 0 |
| is_recurrent | INTEGER | 0 | 0 | 0 |
| is_deterministic | INTEGER | 0 | 1 | 0 |
| created_utc | TEXT | 0 | None | 0 |

### pipeline_steps (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| pipeline_name | TEXT | 1 | None | 0 |
| step_order | INTEGER | 1 | None | 0 |
| entity_name | TEXT | 1 | None | 0 |
| input_artifact | TEXT | 0 | None | 0 |
| output_artifact | TEXT | 0 | None | 0 |
| timeout_s | INTEGER | 0 | None | 0 |
| retry_count | INTEGER | 0 | 0 | 0 |

### pipelines (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| pipeline_name | TEXT | 0 | None | 1 |
| stratum | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |
| trigger_type | TEXT | 0 | None | 0 |
| schedule_cron | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### proc_admg_edges (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| edge_id | TEXT | 0 | None | 1 |
| trace_id | TEXT | 1 | None | 0 |
| src_step_id | TEXT | 1 | None | 0 |
| dst_step_id | TEXT | 1 | None | 0 |
| edge_kind | TEXT | 1 | None | 0 |
| confounder_ref | TEXT | 0 | None | 0 |
| confidence | REAL | 1 | 1.0 | 0 |
| created_utc | TEXT | 1 | None | 0 |

### proc_branch_state (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| branch_id | TEXT | 0 | None | 1 |
| target_id | TEXT | 0 | None | 0 |
| target_fragment | TEXT | 0 | None | 0 |
| current_trace_id | TEXT | 0 | None | 0 |
| last_step_id | TEXT | 0 | None | 0 |
| last_latent_coord | INTEGER | 0 | None | 0 |
| last_proof_id | TEXT | 0 | None | 0 |
| selector_profile | TEXT | 0 | None | 0 |
| status | TEXT | 1 | None | 0 |
| updated_utc | TEXT | 1 | None | 0 |

### proc_proofs (lignes: 6)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| proof_id | TEXT | 0 | None | 1 |
| trace_id | TEXT | 1 | None | 0 |
| step_id | TEXT | 0 | None | 0 |
| proof_kind | TEXT | 1 | None | 0 |
| hash_sha256 | TEXT | 1 | None | 0 |
| utc | TEXT | 1 | None | 0 |
| exit_code | INTEGER | 0 | None | 0 |
| verifier | TEXT | 0 | None | 0 |
| payload_ref | TEXT | 0 | None | 0 |
| verified | INTEGER | 1 | 0 | 0 |
| legacy_proof_id | TEXT | 0 | None | 0 |

### proc_steps (lignes: 46)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| step_id | TEXT | 0 | None | 1 |
| trace_id | TEXT | 1 | None | 0 |
| latent_coord | INTEGER | 1 | None | 0 |
| step_order | INTEGER | 1 | None | 0 |
| step_name | TEXT | 1 | None | 0 |
| actor | TEXT | 1 | None | 0 |
| deterministic | INTEGER | 1 | None | 0 |
| status | TEXT | 1 | None | 0 |
| input_hash | TEXT | 0 | None | 0 |
| output_hash | TEXT | 0 | None | 0 |
| proof_id | TEXT | 0 | None | 0 |
| exit_code | INTEGER | 0 | None | 0 |
| started_utc | TEXT | 1 | None | 0 |
| completed_utc | TEXT | 0 | None | 0 |
| error_code | TEXT | 0 | None | 0 |
| retry_of_step_id | TEXT | 0 | None | 0 |
| legacy_step_id | TEXT | 0 | None | 0 |

### proc_traces (lignes: 26)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| trace_id | TEXT | 0 | None | 1 |
| procedure_name | TEXT | 1 | None | 0 |
| procedure_version | TEXT | 1 | None | 0 |
| interface | TEXT | 1 | None | 0 |
| target_fragment | TEXT | 0 | None | 0 |
| target_id | TEXT | 0 | None | 0 |
| branch_id | TEXT | 0 | None | 0 |
| intent_hash | TEXT | 1 | None | 0 |
| status | TEXT | 1 | None | 0 |
| exit_code | INTEGER | 0 | None | 0 |
| started_utc | TEXT | 1 | None | 0 |
| completed_utc | TEXT | 0 | None | 0 |
| legacy_trace_id | TEXT | 0 | None | 0 |
| wal_entry_id | TEXT | 0 | None | 0 |
| root_proof_id | TEXT | 0 | None | 0 |
| provenance | TEXT | 1 | 'CDP_SEND' | 0 |

### proofs (lignes: 3675)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| action | TEXT | 1 | None | 0 |
| entity_name | TEXT | 0 | None | 0 |
| hash_sha256 | TEXT | 1 | None | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| exit_code | INTEGER | 0 | None | 0 |
| files_modified | TEXT | 0 | None | 0 |
| details | TEXT | 0 | None | 0 |
| targetId | TEXT | 0 | None | 0 |
| skill | TEXT | 0 | None | 0 |
| citizen | TEXT | 0 | None | 0 |
| url_fragment | TEXT | 0 | None | 0 |

### repos (lignes: 143)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| name | TEXT | 0 | None | 1 |
| stratum | TEXT | 1 | None | 0 |
| local_path | TEXT | 1 | None | 0 |
| remote_url | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'inactif' | 0 |
| entity_type | TEXT | 0 | 'REPO' | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| last_validated_utc | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |

### resource_states (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| resource_name | TEXT | 0 | None | 1 |
| resource_type | TEXT | 0 | None | 0 |
| state | TEXT | 0 | None | 0 |
| last_state_change_utc | TEXT | 0 | None | 0 |
| responsible_shard | TEXT | 0 | None | 0 |

### roadmaps (lignes: 8)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| name | TEXT | 0 | None | 1 |
| version | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| steps_total | INTEGER | 0 | None | 0 |
| steps_done | INTEGER | 0 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| last_updated_utc | TEXT | 0 | None | 0 |

### routine_executions (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| execution_id | TEXT | 0 | None | 1 |
| routine_id | TEXT | 1 | None | 0 |
| start_utc | TEXT | 1 | None | 0 |
| end_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| exit_code | INTEGER | 0 | None | 0 |
| entities_touched | TEXT | 0 | None | 0 |

### skill_citizen_employment (lignes: 10)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| skill_name | TEXT | 1 | None | 0 |
| citizen_name | TEXT | 1 | None | 0 |
| role | TEXT | 1 | None | 0 |
| auto_start | INTEGER | 0 | 0 | 0 |
| created_utc | TEXT | 0 | None | 0 |

### skill_primitive_usage (lignes: 5)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| skill_name | TEXT | 1 | None | 0 |
| primitive_name | TEXT | 1 | None | 0 |
| usage_context | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |

### specifications (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | TEXT | 0 | None | 1 |
| type | TEXT | 1 | None | 0 |
| name | TEXT | 1 | None | 0 |
| status | TEXT | 0 | None | 0 |
| adr_link | TEXT | 0 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| created_utc | TEXT | 0 | None | 0 |
| updated_utc | TEXT | 0 | None | 0 |

### strates (lignes: 7)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| name | TEXT | 0 | None | 1 |
| layer | TEXT | 0 | None | 0 |
| owner | TEXT | 0 | None | 0 |
| role | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |

### stratum_governance (lignes: 8)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| stratum | TEXT | 0 | None | 1 |
| responsable_name | TEXT | 1 | None | 0 |
| responsable_path | TEXT | 1 | None | 0 |
| intent_hash | TEXT | 0 | None | 0 |
| last_heartbeat_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'active' | 0 |
| repos_supervises_json | TEXT | 0 | None | 0 |

### supply_chain (lignes: 0)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| entity_name | TEXT | 1 | None | 0 |
| upstream_entity | TEXT | 1 | None | 0 |
| relationship_type | TEXT | 0 | None | 0 |
| verification_status | TEXT | 0 | None | 0 |

### talex_traces (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| trace_id | TEXT | 0 | None | 1 |
| narrative_name | TEXT | 1 | None | 0 |
| act_name | TEXT | 1 | None | 0 |
| scene_name | TEXT | 0 | None | 0 |
| hero_entity | TEXT | 0 | None | 0 |
| quest_objective | TEXT | 0 | None | 0 |
| start_utc | TEXT | 1 | None | 0 |
| end_utc | TEXT | 0 | None | 0 |
| status | TEXT | 0 | None | 0 |
| entropy_before | REAL | 0 | None | 0 |
| entropy_after | REAL | 0 | None | 0 |
| friction_before | REAL | 0 | None | 0 |
| friction_after | REAL | 0 | None | 0 |
| wal_hash | TEXT | 0 | None | 0 |

### timx_signals (lignes: 1)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| signal_id | TEXT | 0 | None | 1 |
| signal_name | TEXT | 1 | None | 0 |
| source_entity | TEXT | 1 | None | 0 |
| qualification | TEXT | 0 | None | 0 |
| deduplication_status | TEXT | 0 | None | 0 |
| target_entity | TEXT | 0 | None | 0 |
| payload_hash | TEXT | 0 | None | 0 |
| emitted_utc | TEXT | 1 | None | 0 |
| received_utc | TEXT | 0 | None | 0 |
| processed_utc | TEXT | 0 | None | 0 |

### wal_entries (lignes: 732)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| entry_id | TEXT | 0 | None | 1 |
| provider | TEXT | 1 | None | 0 |
| hash | TEXT | 1 | None | 0 |
| text | TEXT | 0 | None | 0 |
| is_complete | INTEGER | 1 | 0 | 0 |
| message_count | INTEGER | 1 | 0 | 0 |
| timestamp_utc | TEXT | 1 | None | 0 |
| url | TEXT | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |

### web_subgroup (lignes: 9)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | TEXT | 0 | None | 1 |
| repo_name | TEXT | 1 | None | 0 |
| repo_source | TEXT | 1 | None | 0 |
| local_path | TEXT | 1 | None | 0 |
| stratum | TEXT | 1 | None | 0 |
| layer | TEXT | 1 | None | 0 |
| role | TEXT | 1 | None | 0 |
| status | TEXT | 1 | 'active' | 0 |
| cdp_port | INTEGER | 0 | None | 0 |
| wal_hash | TEXT | 0 | None | 0 |
| created_utc | TEXT | 1 | None | 0 |
| last_verified_utc | TEXT | 1 | None | 0 |

### webx_inventory (lignes: 2)
| Colonne | Type | NotNull | Default | PK |
|---------|------|---------|---------|----|
| id | INTEGER | 0 | None | 1 |
| item_name | TEXT | 1 | None | 0 |
| item_type | TEXT | 1 | None | 0 |
| path | TEXT | 1 | None | 0 |
| hash_sha256 | TEXT | 0 | None | 0 |
| size_bytes | INTEGER | 0 | None | 0 |
| last_modified_utc | TEXT | 0 | None | 0 |
| description | TEXT | 0 | None | 0 |
| status | TEXT | 0 | 'active' | 0 |
| repo_exists | INTEGER | 0 | 0 | 0 |

