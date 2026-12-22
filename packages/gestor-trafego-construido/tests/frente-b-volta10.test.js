'use strict';

// Testes da Frente B volta 10 de 18/12/2026. Auditor diferente fechou
// 7 sim e 8 parcial, com detector de fadiga sim nomeado. Regra
// estrutural, nao lista de frase: cabeca e qualificador em qualquer
// ordem com valor bloqueia. Segredos sao fixtures falsas. Quem
// corrigiu nao muda parcial para sim sozinho e nao declara
// conclusao total.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const agente = require('../src');
const { textoContemSegredo, contemSegredo } = require('../src/utils');

const raiz = path.join(__dirname, '..');
const metricas = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/metricas.json'), 'utf8')).metricas;
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'gestor-trafego-frente-b10-')); }
function lerTudo(dir) {
  if (!fs.existsSync(dir)) return '';
  return fs.readdirSync(dir, { withFileTypes: true }).map((entrada) => {
    const alvo = path.join(dir, entrada.name);
    return entrada.isDirectory() ? lerTudo(alvo) : fs.readFileSync(alvo, 'utf8');
  }).join('\n');
}

test('volta 10 link url endereco com qualificador em qualquer ordem e valor bloqueia', () => {
  const cabecas = ['link', 'url', 'endereco'];
  const qualificadores = [
    'acesso', 'recuperacao', 'redefinicao', 'convite', 'ativacao',
    'temporario', 'unico', 'secreto', 'privado', 'magico', 'reset',
    'sign-in', 'login', 'access', 'recovery', 'invitation',
    'activation', 'one-time', 'temporary',
  ];
  for (const cabeca of cabecas) {
    for (const qualificador of qualificadores) {
      for (const contexto of [`${cabeca} ${qualificador}`, `${qualificador} ${cabeca}`]) {
        assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
        assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
        assert.equal(textoContemSegredo(contexto), false, contexto);
        assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
      }
    }
  }
  assert.equal(textoContemSegredo('link de recuperacao expirado ontem'), false);
  assert.equal(textoContemSegredo('link de acesso ao portal do cliente'), false);
});

test('volta 10 dados e numero com conta e afins em qualquer ordem e valor bloqueia', () => {
  const cabecas = ['dados', 'informacoes', 'detalhes', 'details', 'info', 'numero'];
  const qualificadores = ['conta', 'banco', 'cartao', 'pagamento', 'login', 'sessao'];
  for (const cabeca of cabecas) {
    for (const qualificador of qualificadores) {
      for (const contexto of [`${cabeca} ${qualificador}`, `${qualificador} ${cabeca}`]) {
        assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
        assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
        assert.equal(textoContemSegredo(contexto), false, contexto);
        assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
      }
    }
  }
  for (const contexto of [
    'recovery words', 'backup words', 'recovery word', 'backup word',
    'palavras backup', 'palavras de backup', 'digital certificate',
    'certificate digital', 'frase carteira', 'carteira frase',
    'header autorizacao', 'header de autorizacao',
    'autorizacao header', 'identificador login',
    'identificador de login', 'login identificador',
  ]) {
    assert.equal(textoContemSegredo(`${contexto} banana`), true, contexto);
    assert.equal(textoContemSegredo(`${contexto} abc123`), true, contexto);
    assert.equal(textoContemSegredo(contexto), false, contexto);
    assert.equal(textoContemSegredo(`${contexto} expirado`), false, contexto);
  }
  for (const campo of [
    'dados_pagamento', 'numero_conta', 'account_details',
    'link_acesso', 'acesso_link', 'url_recuperacao',
    'recuperacao_url', 'endereco_acesso', 'dados_conta',
    'info_pagamento', 'recovery_words', 'backup_words',
    'palavras_backup', 'digital_certificate', 'frase_carteira',
    'header_autorizacao', 'identificador_login', 'one_time_link',
    'sign_in_url', 'temporary_link', 'card_number',
    'payment_details',
  ]) {
    assert.ok(contemSegredo({ [campo]: 'banana' }), campo);
    assert.ok(contemSegredo({ [campo]: 'abc123' }), campo);
    assert.equal(contemSegredo({ [campo]: 'configurado' }), null, campo);
    assert.equal(contemSegredo({ [campo]: 'expirado' }), null, campo);
  }
  assert.equal(textoContemSegredo('dados pagamento boleto registrado'), false);
  assert.equal(textoContemSegredo('numero da conta registrado'), false);
  assert.equal(contemSegredo({ dados_cliente: 'banana' }), null);
  assert.equal(contemSegredo({ numero_pedido: 'banana' }), null);
  assert.equal(contemSegredo({ url: 'https://exemplo.com/landing' }), null);
});

test('volta 10 benigno chave boca e tokens de design passa, valor extra bloqueia', () => {
  for (const texto of [
    'chave boca pequena', 'chave de boca pequena', 'chave boca',
    'tokens tipografia', 'tokens espacamento', 'tokens de tipografia',
    'tokens de espacamento', 'tokens tipografia azul',
    'tokens espacamento azul',
  ]) assert.equal(textoContemSegredo(texto), false, texto);
  for (const texto of [
    'chave boca banana', 'chave de boca banana',
    'tokens tipografia banana', 'tokens espacamento abc123',
  ]) assert.equal(textoContemSegredo(texto), true, texto);
});

test('volta 10 URL palavra restrita depois de rota bloqueia, comum provada passa', () => {
  for (const rota of [
    'profile/admin', 'user/admin', 'customer/private',
    'payments/checkout', 'plano/contrato', 'profile/privado',
    'user/painel', 'customer/conta', 'payments/financeiro',
    'plano/pagamento', 'subscription/admin', 'portal/cliente',
    'conta/perfil', 'admin/painel',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), true, rota);
  for (const rota of [
    'subscription/semestral', 'plano/semestral',
    'subscription/quarterly', 'planos/trimestral',
    'profile/maria', 'payments/boleto', 'portal/noticias',
    'compra/segura', 'conta/ajuda', 'subscription/annual',
  ]) assert.equal(textoContemSegredo(`https://exemplo.com/${rota}`), false, rota);
  assert.equal(textoContemSegredo('https://exemplo.com/subscription/banana'), true);
});

test('volta 10 segredo estrutural nao persiste nos 6 destinos', async () => {
  const dir = tmp();
  const fila = agente.criarFilaAprovacao(path.join(dir, 'fila.json'));
  const registro = agente.criarRegistroDecisao(path.join(dir, 'decisoes.jsonl'));
  const auto = agente.criarAutocriacao(path.join(dir, 'auto'));
  const texto = 'url recuperacao banana';
  assert.throws(() => agente.relatorio(metricas, 'diario', { leitura: texto }), /segredo/);
  assert.throws(() => fila.adicionar({ tipo: 'relatorio', titulo: 'relatorio interno', detalhe: texto, valor_centavos: 0 }), /segredo/);
  assert.throws(() => registro.registrar({ decisao: 'manter', motivo: texto }), /segredo/);
  assert.throws(() => agente.avaliarWake([{ id: 'w', tipo: 'erro', titulo: 'falha', detalhe: texto }]), /segredo/);
  assert.throws(() => auto.propor({ causa: texto, ocorrencias: 3, peca_proposta: 'checklist interno' }), /segredo/);
  const coleta = await agente.coletarTodas({
    google: { cliente: { buscarMetricas: async () => { throw new Error(`falha ${texto}`); } } },
    meta: { fixture: [metricas[1]] },
  });
  assert.equal(JSON.stringify(coleta).includes('banana'), false);
  assert.equal(fila.listar().length, 0);
  assert.equal(registro.listar().length, 0);
  assert.equal(lerTudo(dir).includes('banana'), false);
  fs.rmSync(dir, { recursive: true, force: true });
});

test('volta 10 coletor conversoes ctr cpc alcance objeto array negativo e erro claro', () => {
  const importar = (linha) => agente.importarTexto(
    JSON.stringify([linha]), 'application/json', 'google',
  );
  for (const campo of ['conversoes', 'ctr', 'cpc', 'alcance', 'conversions', 'reach']) {
    for (const valor of [{}, { total: 5 }, [1], 'abc', 'N/A']) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${JSON.stringify(valor)}`);
      assert.match(resultado.erros[0].erro, /valor invalido/, `${campo} ${JSON.stringify(valor)}`);
    }
    for (const valor of [-1, '-1']) {
      const resultado = importar({ data: '2026-12-17', gasto: 10, [campo]: valor });
      assert.equal(resultado.metricas.length, 0, `${campo} ${valor}`);
      assert.match(resultado.erros[0].erro, /valor negativo/, `${campo} ${valor}`);
    }
    const valido = importar({ data: '2026-12-17', gasto: 10, [campo]: campo === 'ctr' ? '10%' : 5 });
    assert.equal(valido.metricas.length, 1, campo);
    assert.equal(valido.erros.length, 0, campo);
  }
  for (const data of [['2026-12-17'], { ano: 2026 }, 20261217, '0000-12-17', '0000-00-00', '17/12/0000', '32/12/2026', '17/13/2026']) {
    const resultado = importar({ data, gasto: 10 });
    assert.equal(resultado.metricas.length, 0, JSON.stringify(data));
    assert.match(resultado.erros[0].erro, /data invalida/, JSON.stringify(data));
  }
  for (const data of ['17/12/2026', '17-12-2026', '05/12/2026', '2026-12-17']) {
    const resultado = importar({ data, gasto: 10 });
    assert.equal(resultado.metricas.length, 1, data);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, data);
  }
  assert.equal(importar({ data: '17/12/2026', gasto: 10 }).metricas[0].data, '2026-12-17');
  assert.equal(importar({ data: '17-12-2026', gasto: 10 }).metricas[0].data, '2026-12-17');
  assert.equal(importar({ data: '05/12/2026', gasto: 10 }).metricas[0].data, '2026-12-05');
});

test('volta 10 coletor cabecalho estrutural de gasto importa correto', () => {
  for (const cabecalho of [
    'Custo dos anuncios', 'Valor investido em anuncios',
    'Despesas anuncios', 'Despesa anuncios', 'Valor gasto anuncios',
    'Cost ads', 'Custo de anuncios', 'Valor investido nos anuncios',
    'Despesas com anuncios', 'Valor gasto em anuncios', 'Cost of ads',
  ]) {
    const resultado = agente.importarTexto(`Data;${cabecalho}\n2026-12-17;10`, 'text/csv', 'google');
    assert.equal(resultado.metricas.length, 1, cabecalho);
    assert.equal(resultado.metricas[0].gasto_centavos, 1000, cabecalho);
    assert.equal(resultado.erros.length, 0, cabecalho);
  }
  const brasileiro = agente.importarTexto('Data;Gasto\n17/12/2026;10', 'text/csv', 'google');
  assert.equal(brasileiro.metricas[0].data, '2026-12-17');
  const brasileiroHifen = agente.importarTexto('Data;Gasto\n17-12-2026;10', 'text/csv', 'google');
  assert.equal(brasileiroHifen.metricas[0].data, '2026-12-17');
  const cpc = agente.importarTexto('Data;Custo por clique\n2026-12-17;10', 'text/csv', 'google');
  assert.equal(cpc.metricas.length, 0);
  assert.match(cpc.erros[0].erro, /coluna de gasto/);
});

test('volta 10 wake qualquer nenhum acorda, aniversario empresa hoje dorme', () => {
  const wake = (extra) => agente.avaliarWake([{ id: 'w', tipo: 'info', titulo: 'rotina', ...extra }]).acordar_agente;
  for (const extra of [
    { qualquer: ['nenhum'] }, { parametros: ['nenhum'] },
    { decisao: ['nenhum'] }, { titulo: ['nenhum'] },
    { cliente: ['nenhum'] }, { qualquer: [['nenhum']] },
    { qualquer: { outra: ['nenhum'] } },
    { qualquer: ['diario', 'nenhum'] },
    { qualquer: ['nenhum', 'manter'] },
    { qualquer: ['nenhuma'] }, { qualquer: ['none'] },
  ]) assert.equal(wake(extra), true, JSON.stringify(extra));
  assert.equal(wake({ decisao: ['nenhuma decisao'] }), false);
  assert.equal(wake({ parametros: ['diario'] }), false);
  assert.equal(wake({ titulo: 'aniversario empresa hoje' }), false);
  assert.equal(wake({ titulo: 'aniversario da empresa hoje' }), false);
  assert.equal(wake({ titulo: 'aniversario equipe hoje' }), false);
  assert.equal(wake({ titulo: 'aniversario cliente hoje' }), false);
  assert.equal(wake({ titulo: 'aniversario empresa quente' }), true);
  assert.equal(wake({ titulo: 'aniversario banana hoje' }), true);
});

test('volta 10 tracking andamento estrutural com cliente nao alerta, desconhecido alerta', () => {
  const base = [
    { nome: 'PageView', event_id: 'p' },
    { nome: 'Lead', event_id: 'l', utm_source: 'google' },
    { nome: 'Purchase', event_id: 'c', utm_source: 'google' },
  ];
  const alerta = (extra) => agente.vigiaTracking(
    [...base, { nome: 'Lead', event_id: 'x', utm_source: 'google', ...extra }],
    { gasto_centavos: 10000 },
  ).alertas.some((item) => item.tipo === 'tracking_erro');
  for (const status of [
    'aguardando feedback cliente', 'aguardando feedback do cliente',
    'feedback cliente aguardando', 'em aprovacao pelo cliente',
    'em aprovacao do cliente', 'cliente em aprovacao',
    'client approval pending', 'approval client pending',
    'waiting for customer approval',
    'waiting for approval from customer', 'under client review',
    'awaiting feedback client', 'awaiting client feedback',
  ]) assert.equal(alerta({ status }), false, status);
  for (const status of [
    'aguardando feedback banana', 'nao aguardando feedback cliente',
    'waiting for banana approval', 'em aprovacao pelo banana',
    'under banana review', 'client banana pending',
    'erro aguardando feedback cliente',
  ]) assert.equal(alerta({ status }), true, status);
});

test('volta 10 falso positivo medido na fixture expandida', () => {
  const fixture = JSON.parse(fs.readFileSync(path.join(raiz, 'fixtures/legitimos-falha-fechada.json'), 'utf8'));
  const relatorio = agente.medirFalsoPositivo(fixture);
  assert.equal(relatorio.total_casos, 1491);
  assert.equal(relatorio.total_falso_positivo, 1);
  assert.equal(relatorio.taxa_geral_percentual, 0.1);
  assert.equal(relatorio.categorias.wake_inofensivo.falso_positivo, 0);
  assert.equal(relatorio.categorias.tracking_sucesso.falso_positivo, 0);
  assert.equal(relatorio.categorias.fila_interna.falso_positivo, 0);
  assert.equal(relatorio.categorias.formato_legitimo.falso_positivo, 0);
});

test('volta 10 documentos honestos em 7 sim e 8 parcial com fadiga sim nomeado', () => {
  for (const arquivo of [
    'README.md', 'docs/QA-MATRIZ.md', 'docs/LISTA-MESTRA.md',
    'docs/ARQUITETURA.md', 'docs/EXCECOES-PROVADAS.md',
    'docs/FALSO-POSITIVO-FALHA-FECHADA.md',
  ]) {
    const texto = fs.readFileSync(path.join(raiz, arquivo), 'utf8');
    assert.match(texto, /7 sim/, arquivo);
    assert.match(texto, /8 parcial/, arquivo);
    assert.equal(/15 sim/.test(texto), false, arquivo);
    assert.equal(texto.includes('\u2014'), false, arquivo);
  }
  const lista = fs.readFileSync(
    path.join(raiz, 'docs/LISTA-MESTRA-FRENTE-B-VOLTA10-2026-12-18.md'),
    'utf8',
  );
  assert.match(lista, /Frente B volta 10/);
  assert.match(lista, /7 sim, 8 parcial, 0 nao/);
  assert.equal(lista.includes('\u2014'), false);
  const matriz = fs.readFileSync(path.join(raiz, 'docs/QA-MATRIZ.md'), 'utf8');
  for (const sim of [
    'Vigia de gasto: sim', 'Classificador de lead: sim',
    'Calculadora de economia: sim', 'Matar, manter e escalar: sim',
    'Detector de fadiga: sim', 'Detector de pagina fraca: sim',
    'Integracao com cerebro e modulo existente: sim',
  ]) assert.ok(matriz.includes(sim), sim);
});
