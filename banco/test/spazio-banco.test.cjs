'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {verificaQuota, LIMITS} = require('../../generatore-py/strumenti/banco-spazio-limitato.cjs');
const MiB = 1024 * 1024;
test('prima del file temporaneo conserva la riserva effettiva, compreso il vecchio checkpoint', () => {
  assert.throws(() => verificaQuota({bytes: 20*MiB, existingBytes: 0, directoryBytes: 20*MiB, freeBytes: 520*MiB}), /riserva/);
  assert.doesNotThrow(() => verificaQuota({bytes: 20*MiB, existingBytes: 0, directoryBytes: 20*MiB, freeBytes: 540*MiB}));
});
test('la sostituzione conta il nuovo peso del file, ma tutto lo spazio per scriverlo', () => {
  assert.doesNotThrow(() => verificaQuota({bytes: 30*MiB, existingBytes: 20*MiB, directoryBytes: 80*MiB, freeBytes: 600*MiB}));
  assert.throws(() => verificaQuota({bytes: 30*MiB, existingBytes: 0, directoryBytes: 80*MiB, freeBytes: 600*MiB}), /archivio/);
});
test('un file oltre quota viene respinto anche quando il disco ha spazio', () => {
  assert.throws(() => verificaQuota({bytes: LIMITS.file + 1, existingBytes: 0, directoryBytes: 0, freeBytes: 10000*MiB}), /file/);
});
