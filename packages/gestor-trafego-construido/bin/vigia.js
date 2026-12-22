#!/usr/bin/env node
'use strict';
// Vigia barato de uma rodada. Agendamento externo chama este script.
// Ele avalia eventos de um JSON e so imprime wake quando ha importante.
const fs = require('node:fs');
const path = require('node:path');
const agente = require('../src');
const raiz = path.join(__dirname, '..');
const arquivoEventos = process.argv[2] || path.join(raiz, 'fixtures/eventos-wake.json');
const eventos = JSON.parse(fs.readFileSync(arquivoEventos, 'utf8'));
const wake = agente.criarWakePersistente(path.join(raiz, 'state/wake-estado.json'));
const resultado = wake.avaliar(Array.isArray(eventos) ? eventos : eventos.eventos || []);
console.log(JSON.stringify(resultado, null, 2));
