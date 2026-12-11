/**
 * @fileoverview test-valid.js — Fichier de test valide pour le sandbox VM
 * @version 1.0.0
 */

'use strict';

const crypto = require('crypto');

// Test 1: Vérification de hash SHA-256
const hash = crypto.createHash('sha256').update('test-data').digest('hex');
console.log(`SHA-256 de "test-data": ${hash}`);
console.assert(hash.length === 64, 'Le hash SHA-256 doit faire 64 caractères');

// Test 2: Calcul simple
const result = [1, 2, 3, 4, 5].reduce((acc, val) => acc + val, 0);
console.log(`Somme de [1,2,3,4,5]: ${result}`);
console.assert(result === 15, 'La somme doit être 15');

// Test 3: Manipulation de tableau
const arr = ['a', 'b', 'c'];
const joined = arr.join('-');
console.log(`Tableau joint: ${joined}`);
console.assert(joined === 'a-b-c', 'Le tableau joint doit être "a-b-c"');

// Test 4: Objet et JSON
const obj = { name: 'test', value: 42, active: true };
const json = JSON.stringify(obj);
console.log(`Objet sérialisé: ${json}`);
const parsed = JSON.parse(json);
console.assert(parsed.name === 'test', 'Le nom doit être "test"');
console.assert(parsed.value === 42, 'La valeur doit être 42');

console.log('Tous les tests sont passés.');