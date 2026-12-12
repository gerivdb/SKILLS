/**
 * @fileoverview test-timeout.js — Fichier de test de timeout pour le sandbox VM
 * @version 1.0.0
 */

'use strict';

// Boucle infinie pour tester le timeout
let i = 0;
while (true) {
  i++;
  if (i > 1000000000) break;
}

console.log('Cette ligne ne devrait jamais safficher.');