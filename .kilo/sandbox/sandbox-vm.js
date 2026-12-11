#!/usr/bin/env node
/**
 * @fileoverview sandbox-vm.js — Sandbox pré-merge basée sur Node.js `vm`
 * @version 1.0.0
 * @author Cline (agent LLM, Citizen ENV2)
 *
 * Exécute du code JavaScript/TypeScript dans un contexte V8 isolé
 * pour validation pré-merge. Génère une preuve matérielle
 * (hash SHA-256 + timestamp UTC + intent_hash) à chaque exécution.
 *
 * Usage:
 *   node sandbox-vm.js <code-file> [--timeout <ms>] [--intent-hash <hex>]
 *
 * Exemple:
 *   node sandbox-vm.js ./test-code.js --timeout 120000 --intent-hash 0xSANDBOX_VM_20261210
 */

'use strict';

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { execSync } = require('child_process');
const { runInNewContext } = require('vm');

// ---------------------------------------------------------------------------
// Constantes
// ---------------------------------------------------------------------------
const DEFAULT_TIMEOUT_MS = 120000;
const INTENT_HASH_DEFAULT = '0xSANDBOX_VM_20261210';
const SANDBOX_GLOBALS = {
  console,
  setTimeout,
  clearTimeout,
  setInterval,
  clearInterval,
  JSON,
  Object,
  Array,
  String,
  Number,
  Boolean,
  Promise,
  Error,
  Math,
  Date,
  RegExp,
  Map,
  Set,
  ArrayBuffer,
  Buffer,
};

// ---------------------------------------------------------------------------
// Fonctions utilitaires
// ---------------------------------------------------------------------------

function sha256(data) {
  return crypto.createHash('sha256').update(data).digest('hex');
}

function timestampUtc() {
  return new Date().toISOString();
}

function loadIntentHash(args) {
  const idx = args.indexOf('--intent-hash');
  if (idx !== -1 && args[idx + 1]) {
    return args[idx + 1];
  }
  return INTENT_HASH_DEFAULT;
}

function loadTimeout(args) {
  const idx = args.indexOf('--timeout');
  if (idx !== -1 && args[idx + 1]) {
    const ms = parseInt(args[idx + 1], 10);
    if (!isNaN(ms) && ms > 0) return ms;
  }
  return DEFAULT_TIMEOUT_MS;
}

// ---------------------------------------------------------------------------
// Exécution sandboxée
// ---------------------------------------------------------------------------

/**
 * Exécute un fichier JS dans un contexte V8 isolé.
 * Retourne { success, exitCode, output, error, proof }
 */
function runInSandbox(filePath, timeoutMs, intentHash) {
  const startTime = process.hrtime.bigint();
  let output = '';
  let error = null;
  let exitCode = 0;
  let success = false;

  // Vérifier que le fichier existe
  if (!fs.existsSync(filePath)) {
    return {
      success: false,
      exitCode: 1,
      output: '',
      error: `Fichier introuvable: ${filePath}`,
      proof: buildProof(intentHash, startTime, 1, '', `Fichier introuvable: ${filePath}`),
    };
  }

  // Lire le code
  let code;
  try {
    code = fs.readFileSync(filePath, 'utf8');
  } catch (err) {
    return {
      success: false,
      exitCode: 1,
      output: '',
      error: `Erreur de lecture: ${err.message}`,
      proof: buildProof(intentHash, startTime, 1, '', `Erreur de lecture: ${err.message}`),
    };
  }

  // Créer le contexte sandbox isolé et exécuter le code
  const sandbox = {};
  for (const [key, value] of Object.entries(SANDBOX_GLOBALS)) {
    sandbox[key] = value;
  }
  // Exposer `require` limité (uniquement pour les modules built-in sûrs)
  sandbox.require = (mod) => {
    const allowed = ['crypto', 'path', 'util', 'querystring'];
    if (!allowed.includes(mod)) {
      throw new Error(`Module '${mod}' interdit dans le sandbox`);
    }
    return require(mod);
  };

  // Exécuter le code dans un nouveau contexte V8 isolé
  try {
    const result = runInNewContext(code, sandbox, {
      filename: filePath,
      displayErrors: true,
      timeout: timeoutMs,
    });
    output = String(result ?? '');
    success = true;
    exitCode = 0;
  } catch (err) {
    error = err.message;
    output = String(err.stack ?? err.message);
    // Codes de sortie adaptés
    if (err.message.includes('timeout')) {
      exitCode = 124;
    } else {
      exitCode = 1;
    }
    success = false;
  }

  const endTime = process.hrtime.bigint();
  const durationMs = Number(endTime - startTime) / 1_000_000;

  return {
    success,
    exitCode,
    output,
    error,
    durationMs,
    proof: buildProof(intentHash, startTime, exitCode, output, error),
  };
}

/**
 * Construit l'objet de preuve matérielle.
 */
function buildProof(intentHash, startTime, exitCode, output, error) {
  const endTime = process.hrtime.bigint();
  const durationMs = Number(endTime - startTime) / 1_000_000;
  const payload = {
    intent_hash: intentHash,
    timestamp_utc: timestampUtc(),
    actor: 'sandbox-vm',
    step: 'pre-merge-validation',
    exit_code: exitCode,
    duration_ms: durationMs,
    output_hash: sha256(output || ''),
    error_hash: error ? sha256(error) : null,
  };
  const proofString = JSON.stringify(payload, Object.keys(payload).sort(), 2);
  return {
    ...payload,
    proof_hash: sha256(proofString),
    proof_json: proofString,
  };
}

// ---------------------------------------------------------------------------
// Point d'entrée CLI
// ---------------------------------------------------------------------------

function main() {
  const args = process.argv.slice(2);

  if (args.length === 0 || args.includes('--help') || args.includes('-h')) {
    console.log(`
Usage: node sandbox-vm.js <code-file> [--timeout <ms>] [--intent-hash <hex>]

Exécute un fichier JS dans un contexte V8 isolé pour validation pré-merge.

Options:
  <code-file>     Chemin vers le fichier JavaScript à exécuter
  --timeout <ms>  Timeout d'exécution en millisecondes (défaut: 120000)
  --intent-hash   IntentHash pour la preuve matérielle (défaut: 0xSANDBOX_VM_20261210)
  --help, -h      Affiche cette aide

Exemple:
  node sandbox-vm.js ./test-code.js --timeout 120000 --intent-hash 0xSANDBOX_VM_20261210
`);
    process.exit(0);
  }

  const filePath = path.resolve(args[0]);
  const timeoutMs = loadTimeout(args);
  const intentHash = loadIntentHash(args);

  const result = runInSandbox(filePath, timeoutMs, intentHash);

  // Rapport d'exécution
  console.log('=== Sandbox VM — Résultat ===');
  console.log(`Fichier:        ${filePath}`);
  console.log(`Statut:         ${result.success ? 'SUCCÈS' : 'ÉCHEC'}`);
  console.log(`Code de sortie: ${result.exitCode}`);
  console.log(`Durée (ms):     ${result.durationMs?.toFixed(2) ?? 'N/A'}`);
  console.log(`IntentHash:     ${result.proof.intent_hash}`);
  console.log(`Timestamp UTC:  ${result.proof.timestamp_utc}`);
  console.log(`Proof Hash:     ${result.proof.proof_hash}`);
  console.log('');

  if (result.output) {
    console.log('--- Sortie standard ---');
    console.log(result.output);
    console.log('');
  }

  if (result.error) {
    console.log('--- Erreur ---');
    console.log(result.error);
    console.log('');
  }

  // Écrire le fichier de preuve
  const proofFile = path.join(
    path.dirname(filePath),
    `.sandbox-proof-${path.basename(filePath)}.json`
  );
  fs.writeFileSync(proofFile, JSON.stringify(result.proof, null, 2));
  console.log(`Preuve écrite: ${proofFile}`);

  // Code de sortie du processus
  process.exit(result.exitCode);
}

main();

module.exports = { runInSandbox, buildProof, sha256, timestampUtc };