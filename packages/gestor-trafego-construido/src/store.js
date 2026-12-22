'use strict';

const fs = require('node:fs');
const path = require('node:path');

function garantirDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

function lerJson(arquivo, padrao) {
  if (!fs.existsSync(arquivo)) return padrao;
  return JSON.parse(fs.readFileSync(arquivo, 'utf8'));
}

function gravarJson(arquivo, valor) {
  garantirDir(path.dirname(arquivo));
  const temporario = `${arquivo}.tmp`;
  fs.writeFileSync(temporario, JSON.stringify(valor, null, 2) + '\n');
  fs.renameSync(temporario, arquivo);
  return lerJson(arquivo, null);
}

function lerJsonl(arquivo) {
  if (!fs.existsSync(arquivo)) return [];
  return fs.readFileSync(arquivo, 'utf8').split('\n').filter(Boolean).map((linha) => JSON.parse(linha));
}

function anexarJsonl(arquivo, registro, chaveDedup) {
  garantirDir(path.dirname(arquivo));
  const existentes = lerJsonl(arquivo);
  if (chaveDedup && existentes.some((r) => r[chaveDedup] === registro[chaveDedup])) {
    return { gravado: false, duplicado: true, registro: existentes.find((r) => r[chaveDedup] === registro[chaveDedup]) };
  }
  fs.appendFileSync(arquivo, JSON.stringify(registro) + '\n');
  const relidos = lerJsonl(arquivo);
  return { gravado: true, duplicado: false, registro: relidos[relidos.length - 1], total: relidos.length };
}

module.exports = { garantirDir, lerJson, gravarJson, lerJsonl, anexarJsonl };
