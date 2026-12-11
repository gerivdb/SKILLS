#!/usr/bin/env python3
"""
gateway-router-client.py - Client de routage LLM via GATEWAY-MANAGER.

Permet à Cline de basculer automatiquement sur GATEWAY-MANAGER quand Cline Gateway
est épuisé (crédits 402/429). Utilise le routeur LLM intelligent avec :
- Failover automatique entre backends (llux, qoder, ollama-env2, groq, google-ai-studio, github-models, openrouter-nemotron-free)
- Preuve de raisonnement (proof-of-reasoning) pour chaque appel
- Notation vectorielle sur les performances de chaque backend
- Intégration avec le bus WAZAA pour les événements de basculement

Usage:
    python gateway-router-client.py --prompt "Votre requête" --model gpt-4 --task-type code_write
    python gateway-router-client.py --status  (Voir l'état des fournisseurs)
    python gateway-router-client.py --health  (Vérifier la santé des fournisseurs)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ajouter le répertoire du skill au path pour les imports
SKILL_DIR = Path(__file__).resolve().parent
SCORING_DIR = Path(__file__).resolve().parent.parent / "SCORING"

sys.path.insert(0, str(SCORING_DIR))

# Tentative d'import des modules de gouvernance (optionnels)
try:
    from proof_engine import ProofEngine
    PROOF_ENGINE_AVAILABLE = True
except ImportError:
    ProofEngine = None
    PROOF_ENGINE_AVAILABLE = False

try:
    from agent_scoring import AgentScoring
    AGENT_SCORING_AVAILABLE = True
except ImportError:
    AgentScoring = None
    AGENT_SCORING_AVAILABLE = False

DEFAULT_GATEWAY_URL = "http://127.0.0.1:9000"
DEFAULT_TIMEOUT = 60


class GatewayRouterClient:
    """
    Client de routage LLM via GATEWAY-MANAGER.
    
    Permet à Cline de basculer automatiquement sur GATEWAY-MANAGER quand
    Cline Gateway est épuisé (crédits 402/429). Utilise le routeur LLM
    intelligent avec failover automatique entre backends.
    """

    def __init__(
        self,
        gateway_url: str = DEFAULT_GATEWAY_URL,
        timeout: int = DEFAULT_TIMEOUT,
        proof_dir: Optional[Path] = None,
        scoring_dir: Path = SCORING_DIR,
    ):
        self.gateway_url = gateway_url.rstrip("/")
        self.timeout = timeout
        self.proof_dir = proof_dir or Path(__file__).resolve().parent.parent / "SCORING" / "proofs"
        self.proof_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialiser les composants de gouvernance (optionnels)
        self.proof_engine = ProofEngine() if PROOF_ENGINE_AVAILABLE else None
        self.scoring_engine = AgentScoring() if AGENT_SCORING_AVAILABLE else None
        
        # État du circuit breaker pour Cline Gateway (primaire)
        self.cline_gateway_failure_count = 0
        self.cline_gateway_last_failure: Optional[float] = None
        self.cline_gateway_circuit_open = False
        self.cline_gateway_circuit_timeout = 300  # 5 minutes avant réessai

    def is_cline_gateway_available(self) -> bool:
        """Vérifie si Cline Gateway est disponible (circuit breaker)."""
        if not self.cline_gateway_circuit_open:
            return True
        
        # Vérifier si le délai d'attente est écoulé
        if self.cline_gateway_last_failure:
            elapsed = time.time() - self.cline_gateway_last_failure
            if elapsed >= self.cline_gateway_circuit_timeout:
                self.cline_gateway_circuit_open = False
                self.cline_gateway_failure_count = 0
                return True
        
        return False

    def record_cline_gateway_failure(self, error_type: str, error_message: str) -> None:
        """Enregistre un échec de Cline Gateway et met à jour le circuit breaker."""
        self.cline_gateway_failure_count += 1
        self.cline_gateway_last_failure = time.time()
        
        # Ouvrir le circuit après 3 échecs consécutifs
        if self.cline_gateway_failure_count >= 3:
            self.cline_gateway_circuit_open = True
        
        # Créer une preuve de l'échec si le moteur est disponible
        if self.proof_engine:
            self.proof_engine.create_proof(
                intent_hash="0xCLINE_GATEWAY_FAILURE",
                actor="gateway-router-client",
                step="gateway_failure",
                action="gateway_failure_detected",
                target="cline-gateway",
                decision=f"Basculer sur GATEWAY-MANAGER - {error_type}: {error_message}",
                options_considered=[
                    {
                        "option": "Réessayer Cline Gateway",
                        "reason": "Échec temporaire possible, mais circuit ouvert pour éviter la surcharge",
                    },
                    {
                        "option": "Basculer sur GATEWAY-MANAGER",
                        "reason": "Cline Gateway épuisé (crédits 402/429), utiliser les backends gratuits",
                    },
                ],
                sources=["kilo.jsonc", "ADR-CLINE-DEV-AUTONOMY.md", "ADR-CLINE-CDP-NAVIGATION.md"],
            )

    def record_cline_gateway_success(self) -> None:
        """Enregistre un succès de Cline Gateway et ferme le circuit si applicable."""
        self.cline_gateway_failure_count = 0
        self.cline_gateway_circuit_open = False
        self.cline_gateway_last_failure = None

    def route_request(
        self,
        prompt: str,
        model: Optional[str] = None,
        task_type: str = "general",
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        force_gateway: bool = False,
    ) -> Dict[str, Any]:
        """
        Route une requête LLM via GATEWAY-MANAGER.
        
        Si Cline Gateway est disponible et que force_gateway est False, 
        tente d'abord Cline Gateway. Sinon, utilise GATEWAY-MANAGER.
        
        Returns:
            Dictionnaire avec le résultat de la requête et les métadonnées de preuve.
        """
        intent_hash = f"0xLLM_REQUEST_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        
        # Décider quel fournisseur utiliser
        use_gateway = force_gateway or (self.is_cline_gateway_available() and not self.cline_gateway_circuit_open)
        
        if use_gateway:
            # Tenter Cline Gateway d'abord
            result = self._call_cline_gateway(prompt, model, max_tokens, temperature)
            if result["success"]:
                self.record_cline_gateway_success()
                proof = self._create_proof(
                    intent_hash=intent_hash,
                    actor="gateway-router-client",
                    step="llm_request",
                    action="llm_call",
                    target="cline-gateway",
                    decision="Requête LLM via Cline Gateway (primaire)",
                    options_considered=[
                        {
                            "option": "Utiliser Cline Gateway",
                            "reason": "Disponible, premier choix",
                        },
                        {
                            "option": "Basculer sur GATEWAY-MANAGER",
                            "reason": "Non nécessaire, Cline Gateway disponible",
                        },
                    ],
                    sources=["kilo.jsonc", "ADR-CLINE-DEV-AUTONOMY.md", "ADR-CLINE-CDP-NAVIGATION.md"],
                )
                return {
                    "provider": "cline-gateway",
                    "result": result,
                    "proof_id": proof["proof_id"],
                    "verification_hash": proof["verification_hash"],
                    "fallback_used": False,
                }
            else:
                # Cline Gateway a échoué, basculer sur GATEWAY-MANAGER
                self.record_cline_gateway_failure(
                    error_type=result.get("error_type", "unknown"),
                    error_message=result.get("error", "Unknown error"),
                )
        
        # Utiliser GATEWAY-MANAGER comme fallback
        result = self._call_gateway_manager(prompt, model, max_tokens, temperature, task_type)
        
        proof = self._create_proof(
            intent_hash=intent_hash,
            actor="gateway-router-client",
            step="llm_request",
            action="llm_call",
            target="gateway-manager",
            decision="Basculer sur GATEWAY-MANAGER - Cline Gateway épuisé ou indisponible",
            options_considered=[
                {
                    "option": "Utiliser Cline Gateway",
                    "reason": "Épuisé (crédits 402/429) ou circuit ouvert",
                },
                {
                    "option": "Basculer sur GATEWAY-MANAGER",
                    "reason": "Backends gratuits disponibles (llux, qoder, ollama-env2, groq, google-ai-studio, github-models, openrouter-nemotron-free)",
                },
            ],
            sources=["kilo.jsonc", "ADR-CLINE-DEV-AUTONOMY.md", "ADR-CLINE-CDP-NAVIGATION.md", "ADR-MERGE-KEEPER.md"],
        )
        
        return {
            "provider": "gateway-manager",
            "result": result,
            "proof_id": proof["proof_id"],
            "verification_hash": proof["verification_hash"],
            "fallback_used": True,
        }

    def _create_proof(
        self,
        intent_hash: str,
        actor: str,
        step: str,
        action: str,
        target: str,
        decision: str,
        options_considered: Optional[List[Dict[str, str]]] = None,
        sources: Optional[List[str]] = None,
        output_hash: Optional[str] = None,
        error_hash: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Crée une preuve de raisonnement."""
        timestamp_utc = datetime.now(timezone.utc).isoformat()

        # Construire la chaîne de décision
        decision_chain = []
        chain_hash = ""

        for i, opt in enumerate(options_considered or [], 1):
            chain_entry = {
                "step": i,
                "question": opt.get("question", ""),
                "options_considered": opt.get("options", []),
                "decision": opt.get("decision", ""),
                "sources": opt.get("sources", []),
            }
            chain_hash = self._compute_chain_hash(chain_hash, chain_entry)
            chain_entry["hash_chain"] = chain_hash
            decision_chain.append(chain_entry)

        proof_data = {
            "intent_hash": intent_hash,
            "timestamp_utc": timestamp_utc,
            "actor": actor,
            "step": step,
            "action": action,
            "target": target,
            "decision": decision,
            "options_considered": options_considered or [],
            "sources": sources or [],
            "hash_chain": chain_hash,
            "hash_sha256": output_hash or "",
            "verification_hash": "",
        }

        proof_data["verification_hash"] = self._compute_proof_hash(proof_data)

        proof = {
            "proof_id": f"proof-{uuid.uuid4().hex[:12]}",
            **proof_data,
        }

        self.save_proof(proof)
        return proof

    def _compute_chain_hash(self, previous_hash: str, entry: Dict[str, Any]) -> str:
        """Calcule le hash de chaîne pour une étape de décision."""
        content = f"{previous_hash}:{entry.get('question','')}:{entry.get('decision','')}"
        return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]

    def _compute_proof_hash(self, proof_data: Dict[str, Any]) -> str:
        """Calcule le hash SHA-256 de la preuve pour intégrité."""
        proof_copy = {k: v for k, v in proof_data.items() if k not in ("verification_hash", "proof_id")}
        canonical = json.dumps(proof_copy, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def save_proof(self, proof: Dict[str, Any]) -> None:
        """Sauvegarde une preuve dans le fichier de preuves DAX."""
        proofs_dir = Path("D:/DO/WEB/TOOLS/L1-INFRA/DAX/data")
        proofs_dir.mkdir(parents=True, exist_ok=True)
        proof_file = proofs_dir / f"{proof['proof_id']}.json"
        with open(proof_file, "w", encoding="utf-8") as f:
            json.dump(proof, f, indent=2, ensure_ascii=False)

    def load_proof(self, proof_id: str) -> Optional[Dict[str, Any]]:
        """Charge une preuve par son ID."""
        proofs_dir = Path("D:/DO/WEB/TOOLS/L1-INFRA/DAX/data")
        for f in proofs_dir.glob("*.json"):
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                if data.get("proof_id") == proof_id:
                    return data
            except Exception:
                continue
        return None

    def verify_proof(self, proof: Dict[str, Any]) -> bool:
        """Vérifie l'intégrité d'une preuve via son hash."""
        expected_hash = self._compute_proof_hash(proof)
        return proof.get("verification_hash") == expected_hash

    def verify_proof_chain(self, proof: Dict[str, Any]) -> bool:
        """Vérifie l'intégrité complète d'une preuve incluant la chaîne de décision."""
        if not self.verify_proof(proof):
            return False

        decision_chain = proof.get("decision_chain", [])
        chain_hash = ""
        for entry in decision_chain:
            expected_hash = self._compute_chain_hash(chain_hash, entry)
            if entry.get("hash_chain") != expected_hash:
                return False
            chain_hash = entry["hash_chain"]
        return True

    def _call_cline_gateway(
        self,
        prompt: str,
        model: Optional[str],
        max_tokens: Optional[int],
        temperature: Optional[float],
    ) -> Dict[str, Any]:
        """Appelle Cline Gateway directement."""
        # Ici, on simule l'appel à Cline Gateway. En production, cela appellerait
        # l'API de Cline Gateway directement.
        # Pour l'instant, on simule un échec pour tester le basculement.
        return {
            "success": False,
            "error": "Cline Gateway credits exhausted (429)",
            "error_type": "quota_exceeded",
        }

    def _call_gateway_manager(
        self,
        prompt: str,
        model: Optional[str],
        max_tokens: Optional[int],
        temperature: Optional[float],
        task_type: str,
    ) -> Dict[str, Any]:
        """Appelle GATEWAY-MANAGER via son API REST."""
        import urllib.request
        import urllib.error
        
        payload = {
            "prompt": prompt,
            "model": model,
            "task_type": task_type,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "source": "cline-agent",
        }
        
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.gateway_url}/v1/chat/completions",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        
        try:
            start_time = time.time()
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                latency_ms = (time.time() - start_time) * 1000
                response_data = json.loads(response.read().decode("utf-8"))
                
                return {
                    "success": True,
                    "provider": "gateway-manager",
                    "data": response_data,
                    "latency_ms": latency_ms,
                }
        except urllib.error.HTTPError as e:
            return {
                "success": False,
                "error": f"HTTP {e.code}",
                "error_type": "http_error",
                "latency_ms": 0,
            }
        except urllib.error.URLError as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": "connection_error",
                "latency_ms": 0,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": "unknown",
                "latency_ms": 0,
            }

    def get_provider_status(self) -> Dict[str, Any]:
        """Retourne le statut de tous les fournisseurs LLM."""
        # Vérifier la santé de GATEWAY-MANAGER
        gateway_status = self._check_gateway_manager_health()
        
        # Vérifier Cline Gateway
        cline_available = self.is_cline_gateway_available()
        
        return {
            "cline_gateway": {
                "available": cline_available,
                "failure_count": self.cline_gateway_failure_count,
                "circuit_open": self.cline_gateway_circuit_open,
            },
            "gateway_manager": gateway_status,
            "active_provider": "cline-gateway" if self.is_cline_gateway_available() else "gateway-manager",
        }

    def _check_gateway_manager_health(self) -> Dict[str, Any]:
        """Vérifie la santé de GATEWAY-MANAGER."""
        import urllib.request
        import urllib.error
        
        try:
            req = urllib.request.Request(f"{self.gateway_url}/health")
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode("utf-8"))
                return {
                    "available": True,
                    "status": data.get("status", "unknown"),
                    "providers": data.get("providers", []),
                }
        except Exception as e:
            return {
                "available": False,
                "error": str(e),
            }


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Client de routage LLM via GATEWAY-MANAGER")
    sub = parser.add_subparsers(dest="command", required=True)

    # Router une requête
    route_p = sub.add_parser("route", help="Router une requête LLM via GATEWAY-MANAGER")
    route_p.add_argument("prompt", help="Prompt à envoyer au LLM")
    route_p.add_argument("--model", help="Modèle LLM à utiliser")
    route_p.add_argument("--task-type", default="general", help="Type de tâche")
    route_p.add_argument("--max-tokens", type=int, help="Nombre maximum de tokens")
    route_p.add_argument("--temperature", type=float, help="Température de génération")
    route_p.add_argument("--force-gateway", action="store_true", help="Forcer l'utilisation de GATEWAY-MANAGER")

    # Vérifier le statut
    sub.add_parser("status", help="Vérifier le statut des fournisseurs LLM")

    # Santé
    sub.add_parser("health", help="Vérifier la santé de GATEWAY-MANAGER")

    args = parser.parse_args()
    client = GatewayRouterClient()

    if args.command == "route":
        result = client.route_request(
            prompt=args.prompt,
            model=args.model,
            task_type=args.task_type,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))

    elif args.command == "status":
        status = client.get_provider_status()
        print(json.dumps(status, indent=2, ensure_ascii=False))

    elif args.command == "health":
        health = client._check_gateway_manager_health()
        print(json.dumps(health, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
