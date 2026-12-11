#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
anti_loop_guard.py — Durcissement anti-boucle et plafond de 3 tentatives.
Chemin : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\anti_loop_guard.py

Fournit un garde-fou qui garantit qu'une opération ne dépasse pas 3 tentatives
identiques avant arrêt, empêchant toute boucle infinie dans les adaptateurs CDP.

Usage: depuis un adaptateur, appeler anti_loop_guard.execute() avec une fonction
qui retourne True si la passe a réussi, False sinon.
"""

from __future__ import annotations

import functools
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3


class AntiLoopGuard:
    """
    Garde-fou anti-boucle : limite à 3 tentatives identiques.
    """

    def __init__(self, max_attempts: int = MAX_ATTEMPTS):
        self.max_attempts = max_attempts
        self.attempt_count = 0
        self.last_result: Any = None
        self.stopped = False

    def execute(self, func: Callable[[], Any], *args, **kwargs) -> Any:
        """Exécute func jusqu'à max_attempts fois si elle retourne une valeur
        fausse ou lève une exception. S'arrête après le plafond."""
        self.attempt_count = 0
        self.last_result = None
        self.stopped = False

        while self.attempt_count < self.max_attempts:
            self.attempt_count += 1
            try:
                result = func(*args, **kwargs)
            except Exception as e:
                logger.warning(f"[ANTI_LOOP] tentative {self.attempt_count}/{self.max_attempts} exception: {e}")
                self.last_result = e
                if self.attempt_count >= self.max_attempts:
                    self.stopped = True
                    logger.error(f"[ANTI_LOOP] arret au plafond {self.max_attempts} tentatives")
                    return None
                continue

            if result:
                self.last_result = result
                return result

            logger.warning(f"[ANTI_LOOP] tentative {self.attempt_count}/{self.max_attempts} resultat faux")
            self.last_result = result
            if self.attempt_count >= self.max_attempts:
                self.stopped = True
                logger.error(f"[ANTI_LOOP] arret au plafond {self.max_attempts} tentatives")
                return None

        self.stopped = True
        return None

    def is_stopped(self) -> bool:
        return self.stopped

    def get_attempt_count(self) -> int:
        return self.attempt_count


def anti_loop(max_attempts: int = MAX_ATTEMPTS):
    """
    Décorateur qui applique le garde-fou anti-boucle à une fonction.
    La fonction doit retourner True pour succès, False pour échec.
    """

    def decorator(func: Callable) -> Callable:
        guard = AntiLoopGuard(max_attempts=max_attempts)

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return guard.execute(func, *args, **kwargs)

        wrapper.guard = guard  # type: ignore[attr-defined]
        return wrapper

    return decorator


if __name__ == "__main__":
    # Démonstration : une fonction qui échoue toujours
    class Counter:
        def __init__(self):
            self.value = 0

    counter = Counter()

    def failing_func():
        counter.value += 1
        print(f"  tentative {counter.value}")
        return False

    guard = AntiLoopGuard(max_attempts=3)
    result = guard.execute(failing_func)
    print(f"Resultat: {result}, tentatives: {guard.get_attempt_count()}, arrete: {guard.is_stopped()}")
    assert guard.get_attempt_count() == 3
    assert guard.is_stopped() is True
    print("ANTI_LOOP_GUARD: OK (plafond 3 tentatives respecté)")
