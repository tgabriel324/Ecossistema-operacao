'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

function canonico(valor) {
  if (valor === null || typeof valor !== 'object') return JSON.stringify(valor);
  if (Array.isArray(valor)) return `[${valor.map(canonico).join(',')}]`;
  const chaves = Object.keys(valor).sort();
  return `{${chaves.map((k) => `${JSON.stringify(k)}:${canonico(valor[k])}`).join(',')}}`;
}

function hashDe(valor) {
  return crypto.createHash('sha256').update(canonico(valor), 'utf8').digest('hex');
}

function textoObrigatorio(valor, campo) {
  if (typeof valor !== 'string' || valor.trim() === '') {
    throw new Error(`${campo} obrigatorio: texto nao vazio`);
  }
  return valor;
}

function centavosInteiros(valor, campo, { minimo = 0 } = {}) {
  if (typeof valor !== 'number' || !Number.isInteger(valor) || valor < minimo) {
    throw new Error(`${campo} deve ser inteiro de centavos maior ou igual a ${minimo}`);
  }
  return valor;
}

function contagem(valor, campo) {
  if (valor === undefined || valor === null) return 0;
  if (typeof valor !== 'number' || !Number.isInteger(valor) || valor < 0) {
    throw new Error(`${campo} deve ser contagem inteira maior ou igual a zero`);
  }
  return valor;
}

function dataIsoValida(valor, campo) {
  if (typeof valor !== 'string' || Number.isNaN(Date.parse(valor))) {
    throw new Error(`${campo} deve ser data e hora ISO valida`);
  }
  return new Date(valor).toISOString();
}

function dataDiaValida(valor, campo) {
  if (typeof valor !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(valor)) {
    throw new Error(`${campo} deve ser data AAAA-MM-DD`);
  }
  const d = new Date(`${valor}T00:00:00Z`);
  if (Number.isNaN(d.getTime()) || d.toISOString().slice(0, 10) !== valor) {
    throw new Error(`${campo} nao e data real`);
  }
  return valor;
}

function refSegura(valor, campo) {
  const texto = textoObrigatorio(String(valor ?? ''), campo);
  if (!/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(texto)) {
    throw new Error(`${campo} invalida: so letras, numeros, hifen e sublinhado`);
  }
  return texto;
}

// Segredo nunca entra em registro, log ou retorno. Chave com cara de
// credencial ou dado pessoal direto para a ingestao na hora.
const CHAVES_PROIBIDAS = /(^|_)(token|secret|segredo|password|senha|authorization|api_?key|developer_?token|access_?token|refresh_?token|cpf|email|e_?mail|telefone|phone|whatsapp_numero)($|_)/i;

function recusarSegredoOuPii(valor, caminho = 'raiz') {
  if (!valor || typeof valor !== 'object') return;
  if (Array.isArray(valor)) {
    valor.forEach((item, i) => recusarSegredoOuPii(item, `${caminho}[${i}]`));
    return;
  }
  for (const [chave, filho] of Object.entries(valor)) {
    if (CHAVES_PROIBIDAS.test(chave)) {
      throw new Error(`campo proibido recusado em ${caminho}: ${chave}`);
    }
    recusarSegredoOuPii(filho, `${caminho}.${chave}`);
  }
}

function redigir(texto, segredos = []) {
  let saida = String(texto ?? '');
  for (const segredo of segredos) {
    if (typeof segredo === 'string' && segredo.length >= 4) {
      saida = saida.split(segredo).join('[redigido]');
    }
  }
  return saida
    .replace(/(access_token|developer-token|authorization|api[_-]?key|token|secret|password)=([^&\s"']+)/gi, '$1=[redigido]')
    .replace(/Bearer\s+[A-Za-z0-9._~+/=-]+/g, 'Bearer [redigido]');
}

function garantirDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

// Escrita atomica: temporario no mesmo diretorio, fsync, rename.
// Leitor nunca ve arquivo pela metade. Um escritor por vez e a
// premissa registrada no README, sem trava entre processos.
function escreverAtomico(arquivo, conteudo) {
  garantirDir(path.dirname(arquivo));
  const temporario = `${arquivo}.tmp-${process.pid}-${crypto.randomBytes(6).toString('hex')}`;
  const fd = fs.openSync(temporario, 'w');
  try {
    fs.writeFileSync(fd, conteudo, 'utf8');
    fs.fsyncSync(fd);
  } finally {
    fs.closeSync(fd);
  }
  fs.renameSync(temporario, arquivo);
  return arquivo;
}

function gravarJsonAtomico(arquivo, valor) {
  escreverAtomico(arquivo, `${JSON.stringify(valor, null, 2)}\n`);
  return lerJson(arquivo, null);
}

function lerJson(arquivo, padrao) {
  if (!fs.existsSync(arquivo)) return padrao;
  try {
    return JSON.parse(fs.readFileSync(arquivo, 'utf8'));
  } catch (erro) {
    throw new Error(`JSON ilegivel em ${path.basename(arquivo)}: ${erro.message}`);
  }
}

function gravarJsonlAtomico(arquivo, registros) {
  const conteudo = registros.map((r) => JSON.stringify(r)).join('\n');
  escreverAtomico(arquivo, conteudo ? `${conteudo}\n` : '');
  return lerJsonl(arquivo);
}

function lerJsonl(arquivo) {
  if (!fs.existsSync(arquivo)) return [];
  const linhas = fs.readFileSync(arquivo, 'utf8').split('\n');
  const registros = [];
  linhas.forEach((linha, indice) => {
    if (linha.trim() === '') return;
    try {
      registros.push(JSON.parse(linha));
    } catch (erro) {
      throw new Error(`JSONL ilegivel em ${path.basename(arquivo)} linha ${indice + 1}`);
    }
  });
  return registros;
}

function hashArquivo(arquivo) {
  if (!fs.existsSync(arquivo)) return hashDe('');
  return crypto.createHash('sha256').update(fs.readFileSync(arquivo)).digest('hex');
}

module.exports = {
  canonico,
  hashDe,
  textoObrigatorio,
  centavosInteiros,
  contagem,
  dataIsoValida,
  dataDiaValida,
  refSegura,
  recusarSegredoOuPii,
  redigir,
  garantirDir,
  escreverAtomico,
  gravarJsonAtomico,
  lerJson,
  gravarJsonlAtomico,
  lerJsonl,
  hashArquivo,
};
