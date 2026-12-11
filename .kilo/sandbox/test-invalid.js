/**
 * @fileoverview test-invalid.js — Fichier de test avec erreur de syntaxe pour le sandbox VM
 * @version 1.0.0
 */

'use strict';

// Erreur de syntaxe intentionnelle : parenthèse manquante
const broken = {
  name: "test",
  value: 42,
  // Parenthèse fermante manquante ci-dessous
  items: [1, 2, 3