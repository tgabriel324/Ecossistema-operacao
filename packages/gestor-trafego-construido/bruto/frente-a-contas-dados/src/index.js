'use strict';

const aprovacoes = require('./aprovacoes');
const adaptadores = require('./adaptadores');
const banco = require('./banco');
const motorTeste = require('./motor-teste');
const vigia = require('./vigia');

module.exports = { ...aprovacoes, ...adaptadores, ...banco, ...motorTeste, ...vigia };
