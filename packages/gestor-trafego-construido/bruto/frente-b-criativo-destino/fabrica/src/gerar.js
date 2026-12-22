'use strict';
// Pipeline local da fabrica de criativo.
// Uso: node fabrica/src/gerar.js <entrada.json> [--saida <dir>] [--escala 0.5]
// Gera, por conceito: roteiro.json, legenda.txt, plano-edicao.json e as
// saidas 9:16, 4:5 e 1:1 a partir do asset real autorizado (foto ou video).
// Trava antes de gerar se faltar autorizacao ou prova. Sem envio externo.

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { validarEntrada } = require('./validacao');
const { gerarVariacoes, variacoesSaoDeConceito } = require('./conceitos');
const { montarRoteiro, montarLegenda, planoDeEdicao, FORMATOS } = require('./roteiro');

function temFerramenta(nome) {
  try { execFileSync('which', [nome], { stdio: 'pipe' }); return true; }
  catch { return false; }
}

function acharFonte() {
  const candidatas = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',
  ];
  return candidatas.find((f) => fs.existsSync(f)) || null;
}

function escaparDrawtext(texto) {
  return String(texto)
    .replace(/\\/g, '\\\\').replace(/:/g, '\\:').replace(/'/g, "\\'")
    .replace(/%/g, '\\%').replace(/\[/g, '\\[').replace(/\]/g, '\\]');
}

function quebrarLinhas(texto, maxChars) {
  const palavras = String(texto).split(/\s+/);
  const linhas = [];
  let atual = '';
  for (const p of palavras) {
    if ((atual + ' ' + p).trim().length > maxChars && atual) { linhas.push(atual); atual = p; }
    else atual = (atual + ' ' + p).trim();
  }
  if (atual) linhas.push(atual);
  return linhas; // nunca truncar hook em silencio: fonte encolhe, texto fica inteiro
}

// Asset de teste marcado EXEMPLO, criado por nos, so para provar o pipeline.
// Nunca substitui foto ou video real de cliente.
function criarAssetExemplo(tipo, destino) {
  const fonte = acharFonte();
  const rotulo = fonte
    ? `,drawtext=fontfile=${fonte}:text='EXEMPLO':fontcolor=white:fontsize=90:x=(w-text_w)/2:y=(h-text_h)/2`
    : '';
  if (tipo === 'video') {
    execFileSync('ffmpeg', ['-y', '-f', 'lavfi',
      '-i', 'gradients=s=1080x1350:c0=0x2e5e4e:c1=0xf2e8d5:c2=0xd98c6a:c3=0x334155:x0=0:y0=0:x1=1080:y1=1350:speed=0.02',
      '-vf', `format=yuv420p${rotulo}`, '-t', '6', '-r', '24', destino], { stdio: 'pipe' });
  } else {
    execFileSync('ffmpeg', ['-y', '-f', 'lavfi',
      '-i', 'gradients=s=1200x1500:c0=0x2e5e4e:c1=0xf2e8d5:c2=0xd98c6a:c3=0x334155:x0=0:y0=0:x1=1200:y1=1500',
      '-vf', `format=rgb24${rotulo}`, '-frames:v', '1', destino], { stdio: 'pipe' });
  }
}

function dimensoes(arquivo) {
  const saida = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0',
    '-show_entries', 'stream=width,height,codec_type', '-of', 'json', arquivo], { encoding: 'utf8' });
  const stream = JSON.parse(saida).streams[0];
  return { largura: stream.width, altura: stream.height };
}

function gerarFormato(assetPath, tipo, formato, hook, destino, escala) {
  const largura = Math.round(formato.largura * escala / 2) * 2;
  const altura = Math.round(formato.altura * escala / 2) * 2;
  const fonte = acharFonte();
  let filtro = `scale=${largura}:${altura}:force_original_aspect_ratio=increase,crop=${largura}:${altura}`;
  let overlay = 'sem-overlay';
  if (fonte) {
    const linhas = quebrarLinhas(hook, 22);
    const texto = escaparDrawtext(linhas.join('\n'));
    const base = Math.round(largura * 0.052);
    const tamanho = Math.max(24, linhas.length > 3 ? Math.round(base * 3 / linhas.length) : base);
    filtro += `,drawtext=fontfile=${fonte}:text='${texto}':fontcolor=white:fontsize=${tamanho}`
      + `:box=1:boxcolor=black@0.45:boxborderw=${Math.round(tamanho * 0.35)}`
      + `:x=(w-text_w)/2:y=h-text_h-${Math.round(altura * 0.08)}:line_spacing=8`;
    overlay = 'hook-queimado';
  }
  const args = ['-y', '-i', assetPath];
  if (tipo === 'video') args.push('-t', '15', '-c:a', 'aac', '-shortest');
  args.push('-vf', filtro);
  if (tipo === 'foto') args.push('-frames:v', '1');
  args.push(destino);
  execFileSync('ffmpeg', args, { stdio: 'pipe' });
  return { overlay, esperado: { largura, altura } };
}

function gerar(entradaPath, opcoes = {}) {
  const entrada = JSON.parse(fs.readFileSync(entradaPath, 'utf8'));
  const validacao = validarEntrada(entrada);
  if (!validacao.ok) {
    return { ok: false, etapa: 'validacao', erros: validacao.erros, avisos: validacao.avisos };
  }
  if (!temFerramenta('ffmpeg') || !temFerramenta('ffprobe')) {
    return {
      ok: false, etapa: 'ferramenta',
      erros: ['ffmpeg ou ffprobe ausente: gerar especificacao e roteiro, saida visual fica parcial honesto'],
      avisos: validacao.avisos,
    };
  }
  const baseDir = path.dirname(path.resolve(entradaPath));
  const saidaDir = opcoes.saida || path.join(__dirname, '..', 'saida');
  const escala = opcoes.escala || 1;
  fs.mkdirSync(saidaDir, { recursive: true });

  // Asset exemplo: cria o arquivo de teste marcado, se pedido no JSON.
  let assetPath = path.resolve(baseDir, entrada.asset.arquivo);
  if (!fs.existsSync(assetPath)) {
    if (entrada.asset.exemplo === true && entrada.asset.criarSeAusente === true) {
      assetPath = path.join(saidaDir,
        entrada.asset.tipo === 'video' ? 'asset-exemplo-video.mp4' : 'asset-exemplo-foto.png');
      if (!fs.existsSync(assetPath)) criarAssetExemplo(entrada.asset.tipo, assetPath);
    } else {
      return { ok: false, etapa: 'asset', erros: [`arquivo do asset nao encontrado: ${entrada.asset.arquivo}`], avisos: validacao.avisos };
    }
  }

  const variacoes = gerarVariacoes(entrada.brief, entrada.quantidadeConceitos || 4);
  const relatorio = {
    geradoEm: new Date().toISOString(),
    exemplo: entrada.asset.exemplo === true,
    avisos: validacao.avisos,
    variacaoDeConceitoProvada: variacoesSaoDeConceito(variacoes),
    conceitos: [],
  };

  for (const variacao of variacoes) {
    const dir = path.join(saidaDir, variacao.conceitoId);
    fs.mkdirSync(dir, { recursive: true });
    const roteiro = montarRoteiro(entrada.brief, variacao);
    const legenda = montarLegenda(entrada.brief, variacao);
    const plano = planoDeEdicao(roteiro, FORMATOS);
    fs.writeFileSync(path.join(dir, 'roteiro.json'), JSON.stringify(roteiro, null, 2));
    fs.writeFileSync(path.join(dir, 'legenda.txt'), legenda + '\n');
    fs.writeFileSync(path.join(dir, 'plano-edicao.json'), JSON.stringify(plano, null, 2));

    const saidas = [];
    for (const formato of FORMATOS) {
      const ext = entrada.asset.tipo === 'video' ? 'mp4' : 'png';
      const destino = path.join(dir, `peca-${formato.nome}.${ext}`);
      const { overlay, esperado } = gerarFormato(assetPath, entrada.asset.tipo, formato, variacao.hook, destino, escala);
      const real = dimensoes(destino);
      saidas.push({
        formato: formato.rotulo,
        arquivo: path.relative(saidaDir, destino),
        esperado, real,
        dimensaoConfere: real.largura === esperado.largura && real.altura === esperado.altura,
        overlay,
      });
    }
    relatorio.conceitos.push({ conceitoId: variacao.conceitoId, hook: variacao.hook, estrutura: variacao.estrutura, saidas });
  }

  relatorio.todasDimensoesConferem = relatorio.conceitos
    .every((c) => c.saidas.every((s) => s.dimensaoConfere));
  fs.writeFileSync(path.join(saidaDir, 'relatorio-qa.json'), JSON.stringify(relatorio, null, 2));
  return { ok: relatorio.todasDimensoesConferem && relatorio.variacaoDeConceitoProvada, relatorio, saidaDir };
}

if (require.main === module) {
  const args = process.argv.slice(2);
  const entrada = args[0];
  if (!entrada) { console.error('uso: node gerar.js <entrada.json> [--saida dir] [--escala 0.5]'); process.exit(2); }
  const opcoes = {};
  for (let i = 1; i < args.length; i++) {
    if (args[i] === '--saida') opcoes.saida = args[++i];
    if (args[i] === '--escala') opcoes.escala = Number(args[++i]);
  }
  const resultado = gerar(entrada, opcoes);
  console.log(JSON.stringify(resultado, null, 2));
  process.exit(resultado.ok ? 0 : 1);
}

module.exports = { gerar, dimensoes };
