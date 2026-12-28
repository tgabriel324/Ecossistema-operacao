'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const { validarEntrada } = require('../fabrica/src/validacao');
const { gerarVariacoes, variacoesSaoDeConceito } = require('../fabrica/src/conceitos');
const { montarRoteiro, montarLegenda, planoDeEdicao, FORMATOS } = require('../fabrica/src/roteiro');
const { avaliarFadiga } = require('../fabrica/src/fadiga');
const { gerar } = require('../fabrica/src/gerar');

function entradaValida() {
  return JSON.parse(JSON.stringify(require('../fabrica/exemplos/asset-exemplo.json')));
}

test('validacao aceita entrada completa', () => {
  const v = validarEntrada(entradaValida());
  assert.equal(v.ok, true, v.erros.join('; '));
});

test('trava sem autorizacao de uso comercial', () => {
  const e = entradaValida();
  e.asset.autorizacao.usoComercial = false;
  const v = validarEntrada(e);
  assert.equal(v.ok, false);
  assert.ok(v.erros.some((x) => x.includes('autorizacao')));
});

test('trava pessoa identificavel sem autorizacao de imagem', () => {
  const e = entradaValida();
  e.asset.temPessoaIdentificavel = true;
  assert.equal(validarEntrada(e).ok, false);
});

test('trava sem prova e sem fonte da prova', () => {
  const e = entradaValida();
  e.brief.prova = { tipo: 'visual', descricao: '', fonte: '' };
  const v = validarEntrada(e);
  assert.equal(v.ok, false);
  assert.ok(v.erros.filter((x) => x.includes('prova')).length >= 2);
});

test('trava prova numerica sem data e depoimento sem autorizacao', () => {
  const e = entradaValida();
  e.brief.prova = { tipo: 'numero', descricao: '40 clientes', fonte: 'planilha' };
  assert.equal(validarEntrada(e).ok, false);
  e.brief.prova = { tipo: 'depoimento', descricao: 'ela amou', fonte: 'whatsapp' };
  assert.equal(validarEntrada(e).ok, false);
});

test('trava preco sem fonte e CTA duplicado', () => {
  const e = entradaValida();
  e.brief.preco = { valor: 'R$ 300' };
  assert.equal(validarEntrada(e).ok, false);
  const e2 = entradaValida();
  e2.brief.cta = ['Chama no WhatsApp', 'Liga agora'];
  assert.equal(validarEntrada(e2).ok, false);
});

test('trava travessao gigante no texto', () => {
  const e = entradaValida();
  e.brief.dor = 'medo \u2014 de nao durar';
  assert.equal(validarEntrada(e).ok, false);
});

test('variacao e de conceito, nao de cor', () => {
  const variacoes = gerarVariacoes(entradaValida().brief, 4);
  assert.equal(variacoes.length, 4);
  assert.equal(variacoesSaoDeConceito(variacoes), true);
});

test('roteiro tem CTA unico, filtro data bairro e prova com fonte', () => {
  const brief = entradaValida().brief;
  for (const variacao of gerarVariacoes(brief, 4)) {
    const roteiro = montarRoteiro(brief, variacao);
    assert.equal(typeof roteiro.ctaUnico, 'string');
    assert.ok(roteiro.filtro.bairro);
    assert.ok(roteiro.filtro.janela);
    assert.ok(roteiro.prova.fonte);
    assert.equal(roteiro.blocos[roteiro.blocos.length - 1].bloco, 'cta');
    const legenda = montarLegenda(brief, variacao);
    assert.ok(legenda.includes(brief.bairro));
    assert.ok(!legenda.includes('\u2014'));
    const plano = planoDeEdicao(roteiro, FORMATOS);
    assert.equal(plano.formatos.length, 3);
  }
});

function dias(lista) {
  return lista.map((d, i) => ({ data: `2026-12-${String(i + 1).padStart(2, '0')}`, ...d }));
}

test('fadiga mata peca cansada por metrica', () => {
  const metricas = dias([
    { impressoes: 2000, cliques: 60, conversas: 6, gasto: 60, frequencia: 1.2 },
    { impressoes: 2000, cliques: 58, conversas: 6, gasto: 60, frequencia: 1.4 },
    { impressoes: 2000, cliques: 62, conversas: 6, gasto: 60, frequencia: 1.6 },
    { impressoes: 2000, cliques: 20, conversas: 2, gasto: 60, frequencia: 3.1 },
    { impressoes: 2000, cliques: 18, conversas: 1, gasto: 60, frequencia: 3.4 },
    { impressoes: 2000, cliques: 19, conversas: 2, gasto: 60, frequencia: 3.8 },
  ]);
  const r = avaliarFadiga(metricas);
  assert.equal(r.estado, 'cansada', JSON.stringify(r));
  assert.equal(r.acao, 'matar-e-trocar-conceito');
  assert.ok(r.motivos.length >= 2);
});

test('fadiga mantem peca saudavel', () => {
  const base = { impressoes: 2000, cliques: 60, conversas: 6, gasto: 60, frequencia: 1.5 };
  const r = avaliarFadiga(dias([base, base, base, base, base, base]));
  assert.equal(r.estado, 'saudavel');
  assert.equal(r.acao, 'manter');
});

test('fadiga inconclusiva sem volume, nao mata no escuro', () => {
  const pouco = { impressoes: 100, cliques: 1, conversas: 0, gasto: 5, frequencia: 5 };
  const r = avaliarFadiga(dias([pouco, pouco, pouco, pouco, pouco, pouco]));
  assert.equal(r.estado, 'inconclusivo');
  assert.equal(avaliarFadiga([]).estado, 'inconclusivo');
});

test('pipeline gera 9:16, 4:5 e 1:1 com dimensao provada', { timeout: 120000 }, () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'fabrica-teste-'));
  const entradaPath = path.join(tmp, 'entrada.json');
  const entrada = entradaValida();
  entrada.quantidadeConceitos = 2;
  fs.writeFileSync(entradaPath, JSON.stringify(entrada));
  const resultado = gerar(entradaPath, { saida: path.join(tmp, 'saida'), escala: 0.25 });
  assert.equal(resultado.ok, true, JSON.stringify(resultado.erros || resultado.relatorio));
  assert.equal(resultado.relatorio.todasDimensoesConferem, true);
  assert.equal(resultado.relatorio.variacaoDeConceitoProvada, true);
  for (const conceito of resultado.relatorio.conceitos) {
    assert.deepEqual(conceito.saidas.map((s) => s.formato), ['9:16', '4:5', '1:1']);
    for (const s of conceito.saidas) {
      assert.ok(fs.existsSync(path.join(tmp, 'saida', s.arquivo)), s.arquivo);
    }
    const dir = path.join(tmp, 'saida', conceito.conceitoId);
    assert.ok(fs.existsSync(path.join(dir, 'roteiro.json')));
    assert.ok(fs.existsSync(path.join(dir, 'legenda.txt')));
    assert.ok(fs.existsSync(path.join(dir, 'plano-edicao.json')));
  }
  const relido = JSON.parse(fs.readFileSync(path.join(tmp, 'saida', 'relatorio-qa.json'), 'utf8'));
  assert.equal(relido.todasDimensoesConferem, true);
});

test('pipeline trava e nao gera sem autorizacao', () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'fabrica-trava-'));
  const entrada = entradaValida();
  entrada.asset.autorizacao.usoComercial = false;
  const entradaPath = path.join(tmp, 'entrada.json');
  fs.writeFileSync(entradaPath, JSON.stringify(entrada));
  const resultado = gerar(entradaPath, { saida: path.join(tmp, 'saida') });
  assert.equal(resultado.ok, false);
  assert.equal(resultado.etapa, 'validacao');
  assert.equal(fs.existsSync(path.join(tmp, 'saida')), false);
});
