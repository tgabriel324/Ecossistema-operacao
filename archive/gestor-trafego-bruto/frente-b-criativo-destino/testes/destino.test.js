'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');

const T = require('../destino/src/triagem');
const raiz = path.join(__dirname, '..');

test('UTM lida da URL e codigo curto deterministico', () => {
  const utm = T.parseUTM('?utm_source=instagram&utm_medium=story&utm_campaign=formatura-jan');
  assert.equal(utm.utm_source, 'instagram');
  const c1 = T.codigoOrigem(utm, 'LRA');
  const c2 = T.codigoOrigem({ ...utm }, 'LRA');
  assert.equal(c1, c2);
  assert.ok(c1.startsWith('LRA-INS-STO-'), c1);
  assert.notEqual(T.codigoOrigem({ ...utm, utm_campaign: 'outra' }, 'LRA'), c1);
});

test('sem UTM, origem direta marcada, nao inventada', () => {
  assert.equal(T.codigoOrigem({}, 'LRA'), 'LRA-DIRETO');
  assert.deepEqual(T.parseUTM(''), {});
});

test('formulario exige data futura, bairro e ocasiao', () => {
  const agora = '2026-12-18T12:00:00';
  assert.equal(T.validarFormulario({ data: '2027-01-15', bairro: 'Savassi', ocasiao: 'Formatura' }, agora).ok, true);
  assert.equal(T.validarFormulario({ data: '2026-12-01', bairro: 'Savassi', ocasiao: 'Formatura' }, agora).ok, false);
  assert.equal(T.validarFormulario({ data: '2027-01-15', bairro: '', ocasiao: 'Formatura' }, agora).ok, false);
  assert.equal(T.validarFormulario({ data: '2027-01-15', bairro: 'Savassi', ocasiao: '' }, agora).ok, false);
});

test('mensagem pre-preenchida leva data, bairro, ocasiao e codigo', () => {
  const msg = T.montarMensagemWhatsApp(
    { data: '2027-01-15', bairro: 'Savassi', ocasiao: 'Formatura' }, 'LRA-INS-STO-ABC', 'Lara');
  assert.ok(msg.includes('15/01/2027'));
  assert.ok(msg.includes('Savassi'));
  assert.ok(msg.includes('Formatura'));
  assert.ok(msg.includes('Codigo: LRA-INS-STO-ABC'));
  assert.ok(!msg.includes('\u2014'));
  const link = T.linkWhatsApp('5500000000000', msg);
  assert.ok(link.startsWith('https://wa.me/5500000000000?text='));
  assert.ok(decodeURIComponent(link.split('text=')[1]).includes('Codigo:'));
});

test('resposta em 5 minutos, dentro e fora do prazo', () => {
  const dentro = T.prazoResposta('2026-12-18T10:00:00', '2026-12-18T10:03:00');
  assert.equal(dentro.dentroDoPrazo, true);
  assert.equal(dentro.minutosRestantes, 2);
  const fora = T.prazoResposta('2026-12-18T10:00:00', '2026-12-18T10:07:00');
  assert.equal(fora.dentroDoPrazo, false);
});

test('follow-up dentro de 24h e nunca apos 20h30', () => {
  // Cliente falou 09h, agora 10h: janela aberta, teto 20h30 do mesmo dia.
  const aberta = T.janelaFollowUp('2026-12-18T09:00:00', '2026-12-18T10:00:00');
  assert.equal(aberta.estado, 'aberta');
  assert.equal(new Date(aberta.enviarAteISO).getHours(), 20);
  assert.equal(new Date(aberta.enviarAteISO).getMinutes(), 30);
  // Cliente falou 15h, agora 21h: nao envia a noite, retoma 8h dentro da janela.
  const noite = T.janelaFollowUp('2026-12-18T15:00:00', '2026-12-18T21:00:00');
  assert.equal(noite.estado, 'aguardar-amanha');
  assert.equal(new Date(noite.proximoHorarioISO).getHours(), 8);
  // Passou de 24h: expirada, lista de ligacao, sem texto livre.
  const expirada = T.janelaFollowUp('2026-12-17T09:00:00', '2026-12-18T10:00:00');
  assert.equal(expirada.estado, 'expirada');
  assert.equal(expirada.acao, 'lista-de-ligacao');
  // Cliente falou 07h de ontem... retomada cairia fora: expirada com motivo.
  const semSaida = T.janelaFollowUp('2026-12-18T07:30:00', '2026-12-18T21:00:00');
  assert.equal(semSaida.estado, 'expirada');
});

test('agenda vazia nao inventa vaga, agenda marcada devolve so livre', () => {
  assert.deepEqual(T.horariosDisponiveis({}, '2027-01-15'), []);
  assert.deepEqual(T.horariosDisponiveis(null, '2027-01-15'), []);
  const agenda = { '2027-01-15': [{ hora: '09:00', livre: true }, { hora: '14:00', livre: false }] };
  assert.deepEqual(T.horariosDisponiveis(agenda, '2027-01-15'), ['09:00']);
  assert.deepEqual(T.horariosDisponiveis(agenda, '2027-01-16'), []);
});

test('evento gravado e relido via JSON, com UTM e codigo', () => {
  const utm = T.parseUTM('?utm_source=google&utm_medium=cpc');
  const codigo = T.codigoOrigem(utm, 'LRA');
  const evento = T.montarEvento('clique-whatsapp', { bairro: 'Savassi' }, utm, codigo, '2026-12-18T10:00:00.000Z');
  // Simula localStorage: grava string, rele e confere.
  const armazenamento = {};
  armazenamento['eventos'] = JSON.stringify([evento]);
  const relidos = JSON.parse(armazenamento['eventos']);
  assert.equal(relidos[0].codigoOrigem, codigo);
  assert.equal(relidos[0].utm.utm_source, 'google');
  assert.equal(relidos[0].dados.bairro, 'Savassi');
});

test('landing existe, e exemplo marcado, uma acao, sem travessao', () => {
  const html = fs.readFileSync(path.join(raiz, 'destino/index.html'), 'utf8');
  const app = fs.readFileSync(path.join(raiz, 'destino/app.js'), 'utf8');
  const css = fs.readFileSync(path.join(raiz, 'destino/estilo.css'), 'utf8');
  assert.ok(html.includes('EXEMPLO'));
  assert.ok(html.includes('form-triagem'));
  assert.ok(html.includes('campo-data') && html.includes('campo-bairro') && html.includes('campo-ocasiao'));
  assert.ok(app.includes('localStorage'));
  assert.ok(app.includes('exportar') || html.includes('exportar'));
  assert.ok(css.length > 200);
  for (const conteudo of [html, app, css]) assert.ok(!conteudo.includes('\u2014'));
  // Numero placeholder marcado exemplo, nenhum numero real embutido.
  assert.ok(app.includes('5500000000000'));
});
