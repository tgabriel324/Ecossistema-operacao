'use strict';
// Prova do fluxo clicavel da landing sem navegador: executa triagem.js e
// app.js de verdade num DOM minimo, simula preencher e enviar o formulario,
// confere evento gravado e relido do localStorage e link de WhatsApp montado.
// Nenhum envio externo acontece: window.open e um stub que so registra.

const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

function elemento(id) {
  return {
    id, textContent: '', innerHTML: '', value: '', children: [],
    ouvintes: {},
    addEventListener(tipo, fn) { this.ouvintes[tipo] = fn; },
    appendChild(filho) { this.children.push(filho); },
  };
}

test('fluxo da landing: visita, formulario, evento relido, link montado', () => {
  const raiz = path.join(__dirname, '..');
  const ids = ['regiao', 'faixa-preco', 'codigo-origem', 'utm-resumo', 'lista-eventos',
    'campo-data', 'campo-horario', 'agenda-nota', 'form-triagem', 'campo-ocasiao',
    'campo-bairro', 'form-erro', 'exportar'];
  const elementos = Object.fromEntries(ids.map((id) => [id, elemento(id)]));
  const armazenamento = {};
  const abertos = [];

  const contexto = {
    console,
    URLSearchParams,
    document: {
      getElementById: (id) => elementos[id],
      createElement: () => elemento('novo'),
    },
    localStorage: {
      getItem: (k) => (k in armazenamento ? armazenamento[k] : null),
      setItem: (k, v) => { armazenamento[k] = String(v); },
    },
    window: {
      location: { search: '?utm_source=instagram&utm_medium=story&utm_campaign=formatura-jan' },
      open: (url) => abertos.push(url),
    },
  };
  contexto.globalThis = contexto;
  vm.createContext(contexto);
  vm.runInContext(fs.readFileSync(path.join(raiz, 'destino/src/triagem.js'), 'utf8'), contexto);
  vm.runInContext(fs.readFileSync(path.join(raiz, 'destino/app.js'), 'utf8'), contexto);

  // Visita gravada e codigo de origem na tela.
  assert.ok(elementos['codigo-origem'].textContent.startsWith('LRA-INS-STO-'));
  let eventos = JSON.parse(armazenamento['destino-eventos-v1']);
  assert.equal(eventos.length, 1);
  assert.equal(eventos[0].tipo, 'visita');
  assert.equal(eventos[0].utm.utm_campaign, 'formatura-jan');

  // Envio invalido nao abre WhatsApp e mostra erro.
  elementos['form-triagem'].ouvintes.submit({ preventDefault() {} });
  assert.equal(abertos.length, 0);
  assert.ok(elementos['form-erro'].textContent.includes('Falta'));

  // Preenche e envia: abre link com mensagem pronta e grava evento.
  elementos['campo-ocasiao'].value = 'Formatura';
  elementos['campo-data'].value = '2027-01-15';
  elementos['campo-bairro'].value = 'Savassi';
  elementos['campo-data'].ouvintes.change();
  assert.ok(elementos['agenda-nota'].textContent.includes('Nenhuma vaga'));
  elementos['form-triagem'].ouvintes.submit({ preventDefault() {} });

  assert.equal(abertos.length, 1);
  assert.ok(abertos[0].startsWith('https://wa.me/5500000000000?text='));
  const mensagem = decodeURIComponent(abertos[0].split('text=')[1]);
  assert.ok(mensagem.includes('15/01/2027'));
  assert.ok(mensagem.includes('Savassi'));
  assert.ok(mensagem.includes('Codigo: LRA-INS-STO-'));

  eventos = JSON.parse(armazenamento['destino-eventos-v1']);
  assert.equal(eventos.length, 2);
  assert.equal(eventos[1].tipo, 'clique-whatsapp');
  assert.equal(eventos[1].dados.bairro, 'Savassi');
  assert.equal(eventos[1].codigoOrigem, elementos['codigo-origem'].textContent);
});
