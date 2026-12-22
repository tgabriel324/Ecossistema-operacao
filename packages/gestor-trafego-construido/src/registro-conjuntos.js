'use strict';

// Varredura de toda regra efetiva do codigo, volta 17: conjunto,
// lista, mapa, objeto literal em qualquer posicao, conjunto e
// mapa de runtime preenchidos depois com add, set e push, regex,
// regex dinamica com padrao ou montagem, chamada test, has, get,
// indexOf, match, some, every, find e filter, comparacao de
// texto e indireta concatenada, caso de switch, includes,
// startsWith, endsWith, condicao com texto e condicao numerica
// que decide, ternario, Object.fromEntries, atribuicao em objeto
// ou indice e funcao ou metodo inteiro, de classe e de objeto com
// contexto proprio, em src entram no registro, independente do
// nome. Quem decide liberacao, bloqueio, dedup, silencio,
// duplicada e importacao e liberador ou derivado, nunca nao
// liberador de runtime escondido, como candidatos de gasto e
// receita, tipos explicitos e ids com impressao do wake e
// sequenciasPublicasProvadas. Nao liberador so funcao pura de
// transformacao sem condicional, comparacao, regex ou conjunto
// no corpo inteiro varrido. Cada entrada tem escopo com arquivo,
// linha e contexto, dono por area, prova por tipo, teste,
// contagem de textos e hash do trecho. Teste da volta 17 reprova
// regra nova sem registro, registro sem regra, contagem ou hash
// divergente e classificacao que esconde decisao. Escopo provado
// e src/*.js nas formas enumeradas aqui, nada alem disso e
// afirmado.

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

function ehInicioRegex(fonte, indice) {
  let i = indice - 1;
  while (i >= 0 && /\s/.test(fonte[i])) i -= 1;
  if (i < 0) return true;
  const anterior = fonte[i];
  if ('(=,:;!&|?{}[]+-*%<>^~'.includes(anterior)) return true;
  const palavra = fonte.slice(Math.max(0, i - 9), i + 1).match(/[a-z]+$/);
  return Boolean(palavra && ['return', 'typeof', 'case', 'in', 'of', 'new', 'delete', 'void'].includes(palavra[0]));
}

function pularTexto(fonte, indice) {
  const aspas = fonte[indice];
  let i = indice + 1;
  while (i < fonte.length) {
    if (fonte[i] === '\\') { i += 2; continue; }
    if (fonte[i] === aspas) return i + 1;
    if (aspas !== '`' && fonte[i] === '\n') return i;
    if (aspas === '`' && fonte[i] === '$' && fonte[i + 1] === '{') {
      i = extrairBalanceado(fonte, i + 1).fim;
      continue;
    }
    i += 1;
  }
  return i;
}

function pularRegex(fonte, indice) {
  let i = indice + 1;
  let classe = false;
  while (i < fonte.length) {
    const c = fonte[i];
    if (c === '\\') { i += 2; continue; }
    if (c === '[') classe = true;
    else if (c === ']') classe = false;
    else if (c === '/' && !classe) {
      i += 1;
      while (i < fonte.length && /[a-z]/i.test(fonte[i])) i += 1;
      return i;
    } else if (c === '\n') return i;
    i += 1;
  }
  return i;
}

function extrairBalanceado(fonte, indice) {
  const abre = fonte[indice];
  const fecha = { '(': ')', '[': ']', '{': '}' }[abre];
  let profundidade = 0;
  let i = indice;
  while (i < fonte.length) {
    const c = fonte[i];
    if (c === "'" || c === '"' || c === '`') { i = pularTexto(fonte, i); continue; }
    if (c === '/' && fonte[i + 1] === '/') {
      const fim = fonte.indexOf('\n', i);
      i = fim === -1 ? fonte.length : fim;
      continue;
    }
    if (c === '/' && fonte[i + 1] === '*') {
      const fim = fonte.indexOf('*/', i + 2);
      i = fim === -1 ? fonte.length : fim + 2;
      continue;
    }
    if (c === '/' && ehInicioRegex(fonte, i)) { i = pularRegex(fonte, i); continue; }
    if (c === abre) profundidade += 1;
    else if (c === fecha) {
      profundidade -= 1;
      if (profundidade === 0) return { trecho: fonte.slice(indice, i + 1), fim: i + 1 };
    }
    i += 1;
  }
  return { trecho: fonte.slice(indice), fim: fonte.length };
}

function contarTextos(trecho) {
  let total = 0;
  let i = 0;
  while (i < trecho.length) {
    const c = trecho[i];
    if (c === "'" || c === '"' || c === '`') { total += 1; i = pularTexto(trecho, i); continue; }
    if (c === '/' && trecho[i + 1] === '/') {
      const fim = trecho.indexOf('\n', i);
      i = fim === -1 ? trecho.length : fim;
      continue;
    }
    if (c === '/' && trecho[i + 1] === '*') {
      const fim = trecho.indexOf('*/', i + 2);
      i = fim === -1 ? trecho.length : fim + 2;
      continue;
    }
    if (c === '/' && ehInicioRegex(trecho, i)) { i = pularRegex(trecho, i); continue; }
    i += 1;
  }
  return total;
}

function contextoAntes(fonte, indice, definicoes = []) {
  const antes = fonte.slice(Math.max(0, indice - 300), indice);
  const atribuicao = antes.match(/(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:new\s+(?:Set|Map|WeakSet|WeakMap)\s*)?\(?\s*$/);
  if (atribuicao) return atribuicao[1];
  const propriedade = antes.match(/([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*(?:new\s+(?:Set|Map|WeakSet|WeakMap)\s*)?\(?\s*$/);
  const funcao = contextoEm(definicoes, indice);
  if (propriedade && antes.length - propriedade.index < 80) return `${funcao}.${propriedade[1]}`;
  return funcao;
}

// Definicao inteira de funcao, seta, metodo de classe e metodo de
// objeto, volta 17: contexto e trecho sao o corpo inteiro, sem
// limite de 2000 caracteres, e metodo tem contexto proprio
// qualificado pela classe ou objeto, nao o da funcao anterior.
function definicoesFuncao(fonte, mascarada) {
  const recipientes = [];
  const buscarRecipiente = (regex) => {
    let achado;
    const padrao = new RegExp(regex.source, 'g');
    while ((achado = padrao.exec(mascarada)) !== null) {
      const abertura = mascarada.indexOf('{', achado.index);
      if (abertura === -1) continue;
      recipientes.push({ nome: achado[1], inicio: abertura, fim: extrairBalanceado(fonte, abertura).fim });
    }
  };
  buscarRecipiente(/\bclass\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*(?:extends\s+[^{]+)?\{/);
  buscarRecipiente(/(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*\{/);
  const recipienteEm = (indice) => recipientes
    .filter((item) => indice >= item.inicio && indice < item.fim)
    .sort((a, b) => (a.fim - a.inicio) - (b.fim - b.inicio))[0];
  const definicoes = [];
  const corpoDepois = (indice) => {
    let i = indice;
    while (i < mascarada.length && /\s/.test(mascarada[i])) i += 1;
    if (mascarada[i] === '{') return extrairBalanceado(fonte, i).fim;
    let profundidade = 0;
    while (i < mascarada.length) {
      const c = mascarada[i];
      if ('([{'.includes(c)) profundidade += 1;
      else if (')]}'.includes(c)) {
        if (profundidade === 0) break;
        profundidade -= 1;
      } else if (c === ';' && profundidade === 0) { i += 1; break; }
      i += 1;
    }
    return i;
  };
  let achado;
  const padraoFuncao = /(?:\basync\s+)?\bfunction\s*\*?\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g;
  while ((achado = padraoFuncao.exec(mascarada)) !== null) {
    const abertura = achado.index + achado[0].length - 1;
    const parametros = extrairBalanceado(fonte, abertura);
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: corpoDepois(parametros.fim) });
  }
  const padraoSeta = /(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>/g;
  while ((achado = padraoSeta.exec(mascarada)) !== null) {
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: corpoDepois(achado.index + achado[0].length) });
  }
  // Funcao expressao por efeito, volta 19: const funcDecide igual
  // function, atribuicao em propriedade, async function, gerador
  // e funcao anonima tem entrada de funcao com contexto proprio,
  // nunca comparacao solta em topo.
  const padraoExpressaoAtribuida = /(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s*)?function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\(/g;
  while ((achado = padraoExpressaoAtribuida.exec(mascarada)) !== null) {
    const abertura = achado.index + achado[0].length - 1;
    const parametros = extrairBalanceado(fonte, abertura);
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: corpoDepois(parametros.fim) });
  }
  const padraoAtribuicaoFuncao = /([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*(?:async\s*)?(?:function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\(|(?:\([^)]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>)/g;
  while ((achado = padraoAtribuicaoFuncao.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: corpoDepois(achado.index + achado[0].length) });
  }
  const padraoAnonima = /\b(?:async\s*)?function\s*\*?\s*\(/g;
  while ((achado = padraoAnonima.exec(mascarada)) !== null) {
    const abertura = achado.index + achado[0].length - 1;
    const parametros = extrairBalanceado(fonte, abertura);
    definicoes.push({ nome: `funcao_anonima_${linhaDe(fonte, achado.index)}`, inicio: achado.index, fim: corpoDepois(parametros.fim), anonima: true });
  }
  const padraoSetaGenerica = /(?:\([^()]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>/g;
  while ((achado = padraoSetaGenerica.exec(mascarada)) !== null) {
    definicoes.push({ nome: `seta_anonima_${linhaDe(fonte, achado.index)}`, inicio: achado.index, fim: corpoDepois(achado.index + achado[0].length), anonima: true });
  }
  const padraoPropriedade = /([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*(?:async\s*)?(?:function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\([^)]*\)|(?:\([^)]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>)/g;
  while ((achado = padraoPropriedade.exec(mascarada)) !== null) {
    const recipiente = recipienteEm(achado.index);
    definicoes.push({
      nome: recipiente ? `${recipiente.nome}.${achado[1]}` : achado[1],
      inicio: achado.index,
      fim: corpoDepois(achado.index + achado[0].length),
    });
  }
  const padraoMetodo = /(?:^|[\n{;,}])\s*(?:async\s+|static\s+|get\s+|set\s+|\*\s*)*#?([A-Za-z_$][A-Za-z0-9_$]*)\s*\(([^()]*)\)\s*\{/g;
  while ((achado = padraoMetodo.exec(mascarada)) !== null) {
    if (['if', 'for', 'while', 'switch', 'catch', 'return', 'function', 'else', 'do', 'with'].includes(achado[1])) continue;
    const indiceNome = achado.index + achado[0].indexOf(achado[1]);
    if (/function\s*$/.test(mascarada.slice(Math.max(0, indiceNome - 12), indiceNome))) continue;
    const abertura = achado.index + achado[0].length - 1;
    const recipiente = recipienteEm(indiceNome);
    definicoes.push({
      nome: recipiente ? `${recipiente.nome}.${achado[1]}` : achado[1],
      inicio: indiceNome,
      fim: extrairBalanceado(fonte, abertura).fim,
    });
  }
  // Forma nova por efeito, volta 20: bind, call e apply com
  // destino nomeado, metodo computado com nome do texto original,
  // desestruturacao de array e objeto, ternario de funcoes e
  // funcao retornada por fabrica tem entrada propria e contexto
  // unico, nunca topo solto nem seta anonima repetida.
  const padraoDelegacao20 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\.\s*(bind|call|apply)\s*\(/g;
  while ((achado = padraoDelegacao20.exec(mascarada)) !== null) {
    const abertura = achado.index + achado[0].length - 1;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: extrairBalanceado(fonte, abertura).fim, destino: achado[2] });
  }
  const padraoComputado20 = /(?:^|[\n{;,}])\s*(?:async\s+|static\s+|get\s+|set\s+|\*\s*)*\[\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*\]\s*\(([^()]*)\)\s*\{/g;
  while ((achado = padraoComputado20.exec(fonte)) !== null) {
    const indiceNome = achado.index + achado[0].indexOf('[');
    if (!/^\s*$/.test(mascarada.slice(indiceNome + 1, indiceNome + 1 + achado[2].length + 2))) continue;
    const abertura = achado.index + achado[0].length - 1;
    const recipiente = recipienteEm(indiceNome);
    definicoes.push({
      nome: recipiente ? `${recipiente.nome}.${achado[2]}` : achado[2],
      inicio: indiceNome,
      fim: extrairBalanceado(fonte, abertura).fim,
    });
  }
  const dividirTopo20 = (texto, inicio) => {
    const partes = [];
    let profundidade = 0;
    let comeco = 0;
    for (let i = 0; i < texto.length; i += 1) {
      const c = texto[i];
      if ('([{'.includes(c)) profundidade += 1;
      else if (')]}'.includes(c)) profundidade -= 1;
      else if (c === ',' && profundidade === 0) {
        partes.push({ texto: texto.slice(comeco, i), inicio: inicio + comeco });
        comeco = i + 1;
      }
    }
    partes.push({ texto: texto.slice(comeco), inicio: inicio + comeco });
    return partes;
  };
  const fimFuncaoEm20 = (indice) => {
    const resto = mascarada.slice(indice);
    const seta = resto.match(/^(?:async\s*)?(?:\([^()]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>/);
    if (seta) {
      let i = indice + seta[0].length;
      while (i < mascarada.length && /\s/.test(mascarada[i])) i += 1;
      if (mascarada[i] === '{') return extrairBalanceado(fonte, i).fim;
      let profundidade = 0;
      while (i < mascarada.length) {
        const c = mascarada[i];
        if ('([{'.includes(c)) profundidade += 1;
        else if (')]}'.includes(c)) {
          if (profundidade === 0) break;
          profundidade -= 1;
        } else if (profundidade === 0 && (c === ',' || c === ';' || c === ':')) break;
        i += 1;
      }
      return i;
    }
    const expressao = resto.match(/^(?:async\s*)?function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\(/);
    if (expressao) {
      const abertura = indice + expressao[0].length - 1;
      return corpoDepois(extrairBalanceado(fonte, abertura).fim);
    }
    return null;
  };
  const padraoArray20 = /(?:const|let|var)\s*\[([^\]]*)\]\s*=\s*\[/g;
  while ((achado = padraoArray20.exec(mascarada)) !== null) {
    const abertura = achado.index + achado[0].length - 1;
    const extraido = extrairBalanceado(fonte, abertura);
    const nomes = achado[1].split(',').map((nome) => nome.trim().split('=')[0].trim().replace(/^\.\.\./, ''));
    const elementos = dividirTopo20(mascarada.slice(abertura + 1, extraido.fim - 1), abertura + 1);
    nomes.forEach((nome, indiceNome) => {
      if (!/^[A-Za-z_$][A-Za-z0-9_$]*$/.test(nome) || !elementos[indiceNome]) return;
      const elemento = elementos[indiceNome];
      const deslocamento = elemento.texto.length - elemento.texto.trimStart().length;
      const inicioElemento = elemento.inicio + deslocamento;
      const fimElemento = fimFuncaoEm20(inicioElemento);
      if (fimElemento) definicoes.push({ nome, inicio: inicioElemento, fim: fimElemento });
      else {
        const destino = elemento.texto.trim().match(/^([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)$/);
        if (destino) definicoes.push({ nome, inicio: achado.index, fim: extraido.fim, destino: destino[1] });
      }
    });
  }
  const padraoObjeto20 = /(?:const|let|var)\s*\{([^}]*)\}\s*=\s*(\{|([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*))/g;
  while ((achado = padraoObjeto20.exec(mascarada)) !== null) {
    const pares = achado[1].split(',').map((par) => par.trim()).filter(Boolean).map((par) => {
      const partes = par.split(':').map((parte) => parte.trim().split('=')[0].trim());
      return { origem: partes[0], nome: partes[1] || partes[0] };
    }).filter((par) => /^[A-Za-z_$][A-Za-z0-9_$]*$/.test(par.nome) && /^[A-Za-z_$][A-Za-z0-9_$]*$/.test(par.origem));
    if (achado[2] === '{') {
      const abertura = achado.index + achado[0].length - 1;
      const extraido = extrairBalanceado(fonte, abertura);
      const corpo = mascarada.slice(abertura + 1, extraido.fim - 1);
      for (const par of pares) {
        const propriedade = new RegExp(`(?:^|,)\\s*${par.origem}\\s*:\\s*`).exec(corpo);
        if (!propriedade) continue;
        const inicioElemento = abertura + 1 + propriedade.index + propriedade[0].length;
        const fimElemento = fimFuncaoEm20(inicioElemento);
        if (fimElemento) definicoes.push({ nome: par.nome, inicio: inicioElemento, fim: fimElemento });
      }
    } else if (achado[3]) {
      for (const par of pares) {
        definicoes.push({ nome: par.nome, inicio: achado.index, fim: achado.index + achado[0].length, destino: `${achado[3]}.${par.origem}` });
      }
    }
  }
  const padraoTernario20 = /(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*[^;?]+\?\s*/g;
  while ((achado = padraoTernario20.exec(mascarada)) !== null) {
    const inicioRamo1 = achado.index + achado[0].length;
    const fimRamo1 = fimFuncaoEm20(inicioRamo1);
    if (!fimRamo1) continue;
    let i = fimRamo1;
    while (i < mascarada.length && /\s/.test(mascarada[i])) i += 1;
    if (mascarada[i] !== ':') continue;
    const inicioRamo2 = i + 1 + (mascarada.slice(i + 1).length - mascarada.slice(i + 1).trimStart().length);
    const fimRamo2 = fimFuncaoEm20(inicioRamo2);
    if (!fimRamo2) continue;
    definicoes.push({ nome: `${achado[1]}.ramo1`, inicio: inicioRamo1, fim: fimRamo1 });
    definicoes.push({ nome: `${achado[1]}.ramo2`, inicio: inicioRamo2, fim: fimRamo2 });
  }
  const padraoRetornada20 = /\breturn\s+(?=(?:async\s*)?(?:function\s*\*?\s*[A-Za-z_$]|\([^()]*\)\s*=>|[A-Za-z_$][A-Za-z0-9_$]*\s*=>))/g;
  while ((achado = padraoRetornada20.exec(mascarada)) !== null) {
    const inicioRetornada = achado.index + achado[0].length;
    const fimRetornada = fimFuncaoEm20(inicioRetornada);
    if (!fimRetornada) continue;
    const nomeInterno = mascarada.slice(inicioRetornada).match(/^(?:async\s*)?function\s*\*?\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/);
    const recipiente = [...definicoes]
      .filter((item) => !item.anonima && achado.index >= item.inicio && achado.index < item.fim)
      .sort((a, b) => (a.fim - a.inicio) - (b.fim - b.inicio))[0];
    definicoes.push({
      nome: nomeInterno ? nomeInterno[1] : `${recipiente ? recipiente.nome : 'fabrica'}.retornada`,
      inicio: inicioRetornada,
      fim: fimRetornada,
    });
  }
  const padraoCurried20 = /(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s*)?(?:\([^()]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>\s*(?=(?:async\s*)?(?:function\s*\*?\s*[A-Za-z_$]|\([^()]*\)\s*=>|[A-Za-z_$][A-Za-z0-9_$]*\s*=>))/g;
  while ((achado = padraoCurried20.exec(mascarada)) !== null) {
    const inicioRetornada = achado.index + achado[0].length;
    const fimRetornada = fimFuncaoEm20(inicioRetornada);
    if (!fimRetornada) continue;
    const nomeInterno = mascarada.slice(inicioRetornada).match(/^(?:async\s*)?function\s*\*?\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/);
    definicoes.push({
      nome: nomeInterno ? nomeInterno[1] : `${achado[1]}.retornada`,
      inicio: inicioRetornada,
      fim: fimRetornada,
    });
  }
  // Forma indireta, volta 21: indice, chave, logico, ou,
  // atribuicao separada, callback com contexto proprio,
  // desestruturacao aninhada, chave dinamica, Symbol, Proxy e
  // contexto unico em switch tem entrada propria com destino
  // nomeado, nunca seta anonima sem contexto nem duplicado.
  const nomesFuncao21 = new Set(definicoes.filter((item) => !item.anonima).map((item) => item.nome.split('.').pop()));
  const destinoConhecido21 = (nome) => nomesFuncao21.has(String(nome).split('.').pop())
    || /^[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)+$/.test(String(nome));
  const padraoIndice21 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\[\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\]\s*\[\s*[^\]]+\]/g;
  while ((achado = padraoIndice21.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoChave21 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*(?:\{[^}]*\}|[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:\.\s*([A-Za-z_$][A-Za-z0-9_$]*)|\[\s*([^\]]+)\])/g;
  while ((achado = padraoChave21.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const bruto21 = fonte.slice(achado.index, achado.index + achado[0].length);
    const chaveTexto21 = bruto21.match(/\[\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*\]\s*$/);
    const destinoChave21 = achado[2]
      || (chaveTexto21 ? chaveTexto21[2] : null)
      || (achado[3] ? achado[3].trim() : null);
    if (!destinoChave21) continue;
    const baseChave21 = achado[2] ? bruto21.match(/=\s*([A-Za-z_$][A-Za-z0-9_$]*)/) : bruto21.match(/=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/);
    definicoes.push({
      nome: achado[1],
      inicio: achado.index,
      fim: achado.index + achado[0].length,
      destino: baseChave21 ? `${baseChave21[1]}.${destinoChave21}` : destinoChave21,
    });
  }
  const padraoLogico21 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([^;\n]+?)(?:&&|\|\||\?\?)\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:;|\n|$)/g;
  while ((achado = padraoLogico21.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    if (!destinoConhecido21(achado[3]) && !destinoConhecido21(achado[2].trim())) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[3] });
  }
  const padraoOu21 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:\|\||\?\?)\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g;
  while ((achado = padraoOu21.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    if (!destinoConhecido21(achado[2]) && !destinoConhecido21(achado[3])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoSeparada21 = /(?:^|[;\n{}])\s*(?:let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*;\s*\1\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*|(?:async\s*)?(?:function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\(|\([^()]*\)\s*=>|[A-Za-z_$][A-Za-z0-9_$]*\s*=>))/g;
  while ((achado = padraoSeparada21.exec(mascarada)) !== null) {
    const inicioValor21 = achado.index + achado[0].lastIndexOf(achado[2]);
    const fimValor21 = fimFuncaoEm20(inicioValor21);
    definicoes.push({
      nome: achado[1],
      inicio: achado.index,
      fim: fimValor21 || achado.index + achado[0].length,
      destino: /^[A-Za-z_$]/.test(achado[2]) && !achado[2].includes('=>') ? achado[2] : undefined,
    });
  }
  const padraoAtribuicaoSimples21 = /(?:^|[;\n{}])\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:;|\n|$)/g;
  while ((achado = padraoAtribuicaoSimples21.exec(mascarada)) !== null) {
    if (achado[1] === achado[2]) continue;
    if (!nomesFuncao21.has(achado[2].split('.').pop())) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoCallback21 = /([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\.\s*(find|findIndex|filter|map|flatMap|some|every|forEach|sort|reduce|reduceRight)\s*\(\s*/g;
  while ((achado = padraoCallback21.exec(mascarada)) !== null) {
    const inicioCallback21 = achado.index + achado[0].length;
    const fimCallback21 = fimFuncaoEm20(inicioCallback21);
    const destinoCallback21 = mascarada.slice(inicioCallback21).match(/^([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*[,)]/);
    if (!fimCallback21 && !destinoCallback21) continue;
    definicoes.push({
      nome: `${achado[1]}.${achado[2]}.callback`,
      inicio: inicioCallback21,
      fim: fimCallback21 || inicioCallback21 + destinoCallback21[0].length,
      destino: destinoCallback21 ? destinoCallback21[1] : undefined,
    });
  }
  const padraoAninhadaObjeto21 = /(?:const|let|var)\s*\{\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*\{\s*([A-Za-z_$][A-Za-z0-9_$]*)(?:\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*))?\s*\}\s*\}\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g;
  while ((achado = padraoAninhadaObjeto21.exec(mascarada)) !== null) {
    definicoes.push({
      nome: achado[3] || achado[2],
      inicio: achado.index,
      fim: achado.index + achado[0].length,
      destino: `${achado[4]}.${achado[1]}.${achado[2]}`,
    });
  }
  const padraoAninhadaArray21 = /(?:const|let|var)\s*\[\s*\[\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\]\s*\]\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*|\[)/g;
  while ((achado = padraoAninhadaArray21.exec(mascarada)) !== null) {
    definicoes.push({
      nome: achado[1],
      inicio: achado.index,
      fim: achado.index + achado[0].length,
      destino: achado[2] === '[' ? 'array.aninhado' : achado[2],
    });
  }
  const padraoAninhadaMista21 = /(?:const|let|var)\s*\[\s*\{\s*([A-Za-z_$][A-Za-z0-9_$]*)(?:\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*))?\s*\}\s*\]\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g;
  while ((achado = padraoAninhadaMista21.exec(mascarada)) !== null) {
    definicoes.push({
      nome: achado[2] || achado[1],
      inicio: achado.index,
      fim: achado.index + achado[0].length,
      destino: `${achado[3]}.${achado[1]}`,
    });
  }
  const padraoComputadoDinamico21 = /(?:^|[\n{;,}])\s*(?:async\s+|static\s+|get\s+|set\s+|\*\s*)*\[\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\]\s*\(([^()]*)\)\s*\{/g;
  while ((achado = padraoComputadoDinamico21.exec(mascarada)) !== null) {
    if (achado[1].startsWith('Symbol.')) continue;
    const indiceNome21 = achado.index + achado[0].indexOf('[');
    const abertura21 = achado.index + achado[0].length - 1;
    const recipiente21 = recipienteEm(indiceNome21);
    definicoes.push({
      nome: recipiente21 ? `${recipiente21.nome}.[${achado[1]}]` : `[${achado[1]}]`,
      inicio: indiceNome21,
      fim: extrairBalanceado(fonte, abertura21).fim,
      destino: achado[1],
    });
  }
  const padraoSymbol21 = /(?:^|[\n{;,}])\s*(?:async\s+|static\s+|get\s+|set\s+|\*\s*)*\[\s*Symbol\s*\.\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\]\s*\(([^()]*)\)\s*\{/g;
  while ((achado = padraoSymbol21.exec(mascarada)) !== null) {
    const indiceNome21 = achado.index + achado[0].indexOf('[');
    const abertura21 = achado.index + achado[0].length - 1;
    const recipiente21 = recipienteEm(indiceNome21);
    definicoes.push({
      nome: recipiente21 ? `${recipiente21.nome}.Symbol.${achado[1]}` : `Symbol.${achado[1]}`,
      inicio: indiceNome21,
      fim: extrairBalanceado(fonte, abertura21).fim,
      destino: `Symbol.${achado[1]}`,
    });
  }
  const padraoProxy21 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*new\s+Proxy\s*\(\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g;
  while ((achado = padraoProxy21.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const abertura21 = mascarada.indexOf('(', achado.index + achado[0].indexOf('Proxy'));
    definicoes.push({
      nome: achado[1],
      inicio: achado.index,
      fim: extrairBalanceado(fonte, abertura21).fim,
      destino: achado[2],
    });
  }

  // Forma indireta, volta 22: optional chaining, spread de
  // objeto, defineProperty com value, operador virgula,
  // atribuicao logica composta e module.exports com objeto tem
  // entrada propria e contexto unico, delegacao nomeando
  // destino. Funcao pura continua nao liberador pela
  // classificacao do corpo, delegacao nao vira liberador so
  // pelo nome.
  const padraoOptional22 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\?\.\s*(?:([A-Za-z_$][A-Za-z0-9_$]*)|\[\s*([^\]]+)\])(?:\s*\?\.\s*([A-Za-z_$][A-Za-z0-9_$]*))?/g;
  while ((achado = padraoOptional22.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const bruto22 = fonte.slice(achado.index, achado.index + achado[0].length);
    const chaveTexto22 = bruto22.match(/\?\.\s*\[\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*\]/);
    const destinoOptional22 = achado[3] || (chaveTexto22 ? chaveTexto22[2] : (achado[4] ? achado[4].trim() : 'metodo'));
    definicoes.push({
      nome: achado[1],
      inicio: achado.index,
      fim: achado.index + achado[0].length,
      destino: `${achado[2]}.${destinoOptional22}${achado[5] ? `.${achado[5]}` : ''}`,
    });
  }
  const padraoSpreadAcesso22 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\{\s*\.\.\.\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\}\s*(?:\.\s*([A-Za-z_$][A-Za-z0-9_$]*)|\[\s*([^\]]+)\])/g;
  while ((achado = padraoSpreadAcesso22.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const bruto22 = fonte.slice(achado.index, achado.index + achado[0].length);
    const chaveTexto22 = bruto22.match(/\[\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*\]\s*$/);
    const destinoSpread22 = achado[3] || (chaveTexto22 ? chaveTexto22[2] : (achado[4] ? achado[4].trim() : 'metodo'));
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: `${achado[2]}.${destinoSpread22}` });
  }
  const padraoSpreadDesestrutura22 = /(?:const|let|var)\s*\{\s*([A-Za-z_$][A-Za-z0-9_$]*)(?:\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*))?\s*\}\s*=\s*\{\s*\.\.\.\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\}/g;
  while ((achado = padraoSpreadDesestrutura22.exec(mascarada)) !== null) {
    definicoes.push({ nome: achado[2] || achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: `${achado[3]}.${achado[1]}` });
  }
  const padraoSpreadCopia22 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\{\s*\.\.\.\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\}\s*(?:;|\n|$)/g;
  while ((achado = padraoSpreadCopia22.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: `${achado[2]}.spread` });
  }
  const padraoSpreadArray22 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\[\s*\.\.\.\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\]\s*\[\s*([^\]]+)\]/g;
  while ((achado = padraoSpreadArray22.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: `${achado[2]}[${achado[3].trim()}]` });
  }
  const padraoDefineProperty22 = /\b(Object|Reflect)\s*\.\s*(defineProperty|defineProperties)\s*\(\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*,\s*/g;
  while ((achado = padraoDefineProperty22.exec(mascarada)) !== null) {
    const abertura22 = mascarada.indexOf('(', achado.index);
    const extraido22 = extrairBalanceado(fonte, abertura22);
    const bruto22 = fonte.slice(achado.index, extraido22.fim);
    const chaveDefine22 = bruto22.match(/,\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*,/);
    const valorDefine22 = bruto22.match(/\bvalue\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/)
      || bruto22.match(/\bget\s*:\s*(?:\(\s*\)\s*=>\s*|function\s*\(\s*\)\s*\{\s*return\s+)([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/);
    if (achado[2] === 'defineProperties') {
      const pares22 = [...bruto22.matchAll(/([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*\{\s*value\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g)];
      for (const par22 of pares22) {
        definicoes.push({ nome: `${achado[3]}.${par22[1]}`, inicio: achado.index, fim: extraido22.fim, destino: par22[2] });
      }
      if (!pares22.length) definicoes.push({ nome: `${achado[3]}.defineProperties`, inicio: achado.index, fim: extraido22.fim, destino: achado[3] });
    } else {
      definicoes.push({
        nome: chaveDefine22 ? `${achado[3]}.${chaveDefine22[2]}` : `${achado[3]}.defineProperty`,
        inicio: achado.index,
        fim: extraido22.fim,
        destino: valorDefine22 ? valorDefine22[1] : achado[3],
      });
    }
  }
  const padraoObjectAssign22 = /\bObject\s*\.\s*assign\s*\(\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*,\s*\{/g;
  while ((achado = padraoObjectAssign22.exec(mascarada)) !== null) {
    const abertura22 = mascarada.indexOf('(', achado.index);
    const extraido22 = extrairBalanceado(fonte, abertura22);
    const bruto22 = fonte.slice(achado.index, extraido22.fim);
    const pares22 = [...bruto22.matchAll(/([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g)];
    for (const par22 of pares22) {
      definicoes.push({ nome: `${achado[1]}.${par22[1]}`, inicio: achado.index, fim: extraido22.fim, destino: par22[2] });
    }
  }
  const padraoVirgula22 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\(\s*[^,()]+,\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\)/g;
  while ((achado = padraoVirgula22.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoVirgulaRetorno22 = /\breturn\s+\(\s*[^,()]+,\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\)/g;
  while ((achado = padraoVirgulaRetorno22.exec(mascarada)) !== null) {
    const recipiente22 = [...definicoes]
      .filter((item) => !item.anonima && achado.index >= item.inicio && achado.index < item.fim)
      .sort((a, b) => (a.fim - a.inicio) - (b.fim - b.inicio))[0];
    definicoes.push({
      nome: `${recipiente22 ? recipiente22.nome : 'fabrica'}.retornada`,
      inicio: achado.index,
      fim: achado.index + achado[0].length,
      destino: achado[1],
    });
  }
  const padraoLogicaComposta22 = /(?:^|[;\n{}])\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(\?\?=|\|\|=|&&=)\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g;
  while ((achado = padraoLogicaComposta22.exec(mascarada)) !== null) {
    if (!destinoConhecido21(achado[3]) && !achado[1].includes('.') && !achado[3].includes('.')) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[3] });
  }
  const padraoExportsPropriedade22 = /\b(module\s*\.\s*exports|exports)\s*\.\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*|(?:async\s*)?(?:function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\(|\([^()]*\)\s*=>|[A-Za-z_$][A-Za-z0-9_$]*\s*=>))/g;
  while ((achado = padraoExportsPropriedade22.exec(mascarada)) !== null) {
    const inicioValor22 = achado.index + achado[0].lastIndexOf(achado[3]);
    const fimValor22 = fimFuncaoEm20(inicioValor22);
    const baseExportsPropriedade24 = achado[1].replace(/\s+/g, '');
    const destinoExports24 = /^[A-Za-z_$]/.test(achado[3]) && !achado[3].includes('=>') && !achado[3].startsWith('function') && !achado[3].startsWith('async') ? achado[3] : undefined;
    definicoes.push({
      nome: `${baseExportsPropriedade24}.${achado[2]}`,
      inicio: achado.index,
      fim: fimValor22 || achado.index + achado[0].length,
      destino: destinoExports24,
    });
    definicoes.push({
      nome: `${baseExportsPropriedade24 === 'exports' ? 'module.exports' : 'exports'}.${achado[2]}`,
      inicio: achado.index,
      fim: fimValor22 || achado.index + achado[0].length,
      destino: destinoExports24,
    });
  }
  const padraoExportsObjeto22 = /\b(module\s*\.\s*exports|exports)\s*=\s*\{/g;
  while ((achado = padraoExportsObjeto22.exec(mascarada)) !== null) {
    const abertura22 = mascarada.indexOf('{', achado.index);
    const extraido22 = extrairBalanceado(fonte, abertura22);
    const baseExports22 = achado[1].replace(/\s+/g, '');
    const corpo22 = mascarada.slice(abertura22 + 1, extraido22.fim - 1);
    const partes22 = dividirTopo20(corpo22, abertura22 + 1);
    for (const parte22 of partes22) {
      const textoParte22 = parte22.texto.trim();
      if (!textoParte22) continue;
      const inicioParte22 = parte22.inicio + (parte22.texto.length - parte22.texto.trimStart().length);
      const spread22 = textoParte22.match(/^\.\.\.\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)$/);
      if (spread22) {
        definicoes.push({ nome: `${baseExports22}.spread.${spread22[1].split('.').pop()}`, inicio: inicioParte22, fim: inicioParte22 + textoParte22.length, destino: spread22[1] });
        continue;
      }
      const par22 = textoParte22.match(/^([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*([\s\S]+)$/);
      if (par22) {
        const valor22 = par22[2].trim();
        const inicioValor22 = inicioParte22 + textoParte22.indexOf(valor22);
        const fimValor22 = fimFuncaoEm20(inicioValor22);
        definicoes.push({
          nome: `${baseExports22}.${par22[1]}`,
          inicio: inicioParte22,
          fim: fimValor22 || inicioParte22 + textoParte22.length,
          destino: /^[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*$/.test(valor22) ? valor22 : undefined,
        });
        continue;
      }
      const shorthand22 = textoParte22.match(/^([A-Za-z_$][A-Za-z0-9_$]*)$/);
      if (shorthand22) {
        definicoes.push({ nome: `${baseExports22}.${shorthand22[1]}`, inicio: inicioParte22, fim: inicioParte22 + textoParte22.length, destino: shorthand22[1] });
        continue;
      }
      const metodo22 = textoParte22.match(/^(?:async\s+)?([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/);
      if (metodo22) {
        definicoes.push({ nome: `${baseExports22}.${metodo22[1]}`, inicio: inicioParte22, fim: inicioParte22 + textoParte22.length });
      }
    }
  }


  // Forma delegada, volta 23: ternario de delegacao, atribuicao
  // em cadeia, padrao em desestruturacao de objeto e array,
  // campo estatico e de instancia de classe e Reflect.set tem
  // contexto proprio e unico com destino nomeado. Gerador,
  // getter, IIFE e async ja entram pelas formas acima e a
  // classificacao por retorno, yield e seta decide derivado.
  const destinoConhecido23 = (nome) => nomesFuncao21.has(String(nome).split('.').pop())
    || /^[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)+$/.test(String(nome));
  const padraoTernario23 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*[^;?\n]+\?\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:;|\n|$)/g;
  while ((achado = padraoTernario23.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    if (!destinoConhecido23(achado[2]) && !destinoConhecido23(achado[3])) continue;
    if (!nomesFuncao21.has(achado[2].split('.').pop())
      && !nomesFuncao21.has(achado[3].split('.').pop())) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoCadeia23 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:;|\n|$)/g;
  while ((achado = padraoCadeia23.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1]) || achado[1] === achado[2]) continue;
    if (!nomesFuncao21.has(achado[3].split('.').pop())) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[3] });
    definicoes.push({ nome: achado[2], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[3] });
  }
  const padraoPadraoObjeto23 = /(?:const|let|var)\s*\{([^}]*)\}\s*=/g;
  while ((achado = padraoPadraoObjeto23.exec(mascarada)) !== null) {
    for (const parte of dividirTopo20(achado[1], achado.index)) {
      const padrao = parte.texto.trim().match(/^(?:([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*)?([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)$/);
      if (!padrao || !destinoConhecido23(padrao[3])) continue;
      definicoes.push({ nome: padrao[2], inicio: achado.index, fim: achado.index + achado[0].length, destino: padrao[3] });
    }
  }
  const padraoPadraoArray23 = /(?:const|let|var)\s*\[([^\]]*)\]\s*=/g;
  while ((achado = padraoPadraoArray23.exec(mascarada)) !== null) {
    for (const parte of dividirTopo20(achado[1], achado.index)) {
      const padrao = parte.texto.trim().match(/^([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)$/);
      if (!padrao || !destinoConhecido23(padrao[2])) continue;
      definicoes.push({ nome: padrao[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: padrao[2] });
    }
  }
  const padraoCampoClasse23 = /(?:^|[\n{;])\s*(?:static\s+)?#?([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*;/g;
  while ((achado = padraoCampoClasse23.exec(mascarada)) !== null) {
    const indiceNome = achado.index + achado[0].indexOf(achado[1]);
    const recipiente = recipienteEm(indiceNome);
    if (!recipiente || !destinoConhecido23(achado[2])) continue;
    let profundidade = 0;
    for (let i = recipiente.inicio; i < indiceNome; i += 1) {
      if (mascarada[i] === '{') profundidade += 1;
      else if (mascarada[i] === '}') profundidade -= 1;
    }
    if (profundidade !== 1) continue;
    definicoes.push({
      nome: `${recipiente.nome}.${achado[1]}`,
      inicio: indiceNome,
      fim: achado.index + achado[0].length,
      destino: achado[2],
    });
  }
  const padraoReflectSet23 = /\bReflect\s*\.\s*set\s*\(\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*,/g;
  while ((achado = padraoReflectSet23.exec(mascarada)) !== null) {
    const abertura = mascarada.indexOf('(', achado.index);
    const extraido = extrairBalanceado(fonte, abertura);
    const bruto = fonte.slice(achado.index, extraido.fim);
    const chave = bruto.match(/,\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*,\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/);
    if (!chave) continue;
    definicoes.push({
      nome: `${achado[1]}.${chave[2]}`,
      inicio: achado.index,
      fim: extraido.fim,
      destino: chave[3],
    });
  }

  // Forma delegada, volta 24: bracket com chave, Map get
  // encadeado, retorno de fabrica que retorna decisor,
  // exports nome exato, swap por desestruturacao de array em
  // atribuicao e Set values next value ou spread de Set com
  // indice tem contexto proprio e unico com destino nomeado.
  // Decisor derivado nunca nao liberador pela classificacao.
  const padraoMapEncadeado24 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*new\s+Map\s*\(/g;
  while ((achado = padraoMapEncadeado24.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const abertura24 = mascarada.indexOf('(', achado.index + achado[0].indexOf('Map'));
    const extraido24 = extrairBalanceado(fonte, abertura24);
    const resto24 = mascarada.slice(extraido24.fim, extraido24.fim + 80);
    if (!/^\s*\.\s*get\s*\(/.test(resto24)) continue;
    const bruto24 = fonte.slice(achado.index, extraido24.fim);
    const destino24 = bruto24.match(/,\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\]/);
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: extraido24.fim, destino: destino24 ? destino24[1] : 'Map.get' });
  }
  const padraoSetEncadeado24 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*(?:new\s+Set\s*\(|\[\s*\.\.\.\s*new\s+Set\s*\()/g;
  while ((achado = padraoSetEncadeado24.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const abertura24 = mascarada.indexOf('(', achado.index + achado[0].indexOf('Set'));
    const extraido24 = extrairBalanceado(fonte, abertura24);
    const resto24 = mascarada.slice(extraido24.fim, extraido24.fim + 100);
    const encadeado24 = /^\s*\.\s*values\s*\(\s*\)\s*\.\s*next\s*\(\s*\)\s*\.\s*value/.test(resto24)
      || /^\s*\]\s*\[\s*[^\]]+\]/.test(resto24);
    if (!encadeado24) continue;
    const bruto24 = fonte.slice(abertura24, extraido24.fim);
    const destino24 = bruto24.match(/\(\s*\[\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/);
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: extraido24.fim, destino: destino24 ? destino24[1] : 'Set.values' });
  }
  const retornoFabrica24 = new Map();
  for (const definicao24 of definicoes) {
    if (definicao24.anonima || definicao24.nome.includes('.')) continue;
    const corpo24 = mascarada.slice(definicao24.inicio, definicao24.fim);
    const retorno24 = corpo24.match(/\breturn\s+([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*;/);
    if (retorno24 && retorno24[1] !== definicao24.nome) retornoFabrica24.set(definicao24.nome, retorno24[1]);
  }
  const padraoRetornoFabrica24 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g;
  while ((achado = padraoRetornoFabrica24.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1]) || achado[1] === achado[2]) continue;
    if (!retornoFabrica24.has(achado[2])) continue;
    const abertura24 = mascarada.indexOf('(', achado.index + achado[0].length - 1);
    definicoes.push({
      nome: achado[1],
      inicio: achado.index,
      fim: extrairBalanceado(fonte, abertura24).fim,
      destino: retornoFabrica24.get(achado[2]),
    });
  }
  const padraoSwapArray24 = /(?:^|[;\n{}])\s*\[([^\]]*)\]\s*=\s*\[/g;
  while ((achado = padraoSwapArray24.exec(mascarada)) !== null) {
    const abertura24 = achado.index + achado[0].length - 1;
    const extraido24 = extrairBalanceado(fonte, abertura24);
    const nomes24 = achado[1].split(',').map((nome) => nome.trim().split('=')[0].trim().replace(/^\.\.\./, ''));
    const elementos24 = dividirTopo20(mascarada.slice(abertura24 + 1, extraido24.fim - 1), abertura24 + 1);
    nomes24.forEach((nome24, indice24) => {
      if (!/^[A-Za-z_$][A-Za-z0-9_$]*$/.test(nome24) || !elementos24[indice24]) return;
      const destino24 = elementos24[indice24].texto.trim()
        .match(/^([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)$/);
      if (destino24) definicoes.push({ nome: nome24, inicio: achado.index, fim: extraido24.fim, destino: destino24[1] });
    });
  }

  // Forma indireta, volta 25: WeakMap get encadeado e por
  // variavel com set, Map por variavel com get, gerador com
  // yield e next value direto e por iterador, defineProperty
  // e defineProperties em exports e module.exports com value
  // e get, spread de array literal e de variavel com indice,
  // array literal com indice e decisor como valor padrao de
  // parametro tem entrada propria com destino nomeado. Pai
  // com decisor padrao nunca nao liberador.
  const padraoWeakMapEncadeado25 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*new\s+(WeakMap|Map)\s*\(/g;
  while ((achado = padraoWeakMapEncadeado25.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const abertura25 = mascarada.indexOf('(', achado.index + achado[0].indexOf(achado[2]));
    const extraido25 = extrairBalanceado(fonte, abertura25);
    const resto25 = mascarada.slice(extraido25.fim, extraido25.fim + 80);
    if (!/^\s*\.\s*get\s*\(/.test(resto25)) continue;
    const bruto25 = fonte.slice(achado.index, extraido25.fim);
    const destino25 = bruto25.match(/,\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\]/);
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: extraido25.fim, destino: destino25 ? destino25[1] : `${achado[2]}.get` });
  }
  const destinoMapaVariavel25 = new Map();
  const padraoMapaSet25 = /\b([A-Za-z_$][A-Za-z0-9_$]*)\s*\.\s*set\s*\(/g;
  while ((achado = padraoMapaSet25.exec(mascarada)) !== null) {
    const abertura25 = mascarada.indexOf('(', achado.index);
    const extraido25 = extrairBalanceado(fonte, abertura25);
    const bruto25 = fonte.slice(achado.index, extraido25.fim);
    const destino25 = bruto25.match(/,\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\)\s*$/);
    if (destino25) destinoMapaVariavel25.set(achado[1], destino25[1]);
  }
  const padraoMapaGetVariavel25 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\.\s*get\s*\(/g;
  while ((achado = padraoMapaGetVariavel25.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1]) || !destinoMapaVariavel25.has(achado[2])) continue;
    const abertura25 = mascarada.indexOf('(', achado.index + achado[0].length - 1);
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: extrairBalanceado(fonte, abertura25).fim, destino: destinoMapaVariavel25.get(achado[2]) });
  }
  const destinoGerador25 = new Map();
  for (const definicao25 of definicoes) {
    if (definicao25.anonima || definicao25.nome.includes('.')) continue;
    const corpo25 = mascarada.slice(definicao25.inicio, definicao25.fim);
    const yield25 = corpo25.match(/\byield\s+([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/);
    if (yield25) destinoGerador25.set(definicao25.nome, yield25[1]);
  }
  const padraoYieldDireto25 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\([^)]*\)\s*\.\s*next\s*\(\s*\)\s*\.\s*value/g;
  while ((achado = padraoYieldDireto25.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1]) || !destinoGerador25.has(achado[2])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: destinoGerador25.get(achado[2]) });
  }
  const destinoIterador25 = new Map();
  const padraoIterador25 = /(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g;
  while ((achado = padraoIterador25.exec(mascarada)) !== null) {
    if (destinoGerador25.has(achado[2])) destinoIterador25.set(achado[1], destinoGerador25.get(achado[2]));
  }
  const padraoYieldIterador25 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\.\s*next\s*\(\s*\)\s*\.\s*value/g;
  while ((achado = padraoYieldIterador25.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1]) || !destinoIterador25.has(achado[2])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: destinoIterador25.get(achado[2]) });
  }
  const padraoSpreadArrayLiteral25 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\[\s*\.\.\.\s*\[\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)[^\]]*\]\s*\]\s*\[\s*[^\]]+\]/g;
  while ((achado = padraoSpreadArrayLiteral25.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoArrayLiteralIndice25 = /(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=\s*\[\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)[^\]]*\]\s*\[\s*[^\]]+\]/g;
  while ((achado = padraoArrayLiteralIndice25.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    definicoes.push({ nome: achado[1], inicio: achado.index, fim: achado.index + achado[0].length, destino: achado[2] });
  }
  const padraoDefineExports25 = /\b(?:Object|Reflect)\s*\.\s*(defineProperty|defineProperties)\s*\(\s*(module\s*\.\s*exports|exports)\s*,/g;
  while ((achado = padraoDefineExports25.exec(mascarada)) !== null) {
    const abertura25 = mascarada.indexOf('(', achado.index);
    const extraido25 = extrairBalanceado(fonte, abertura25);
    const bruto25 = fonte.slice(achado.index, extraido25.fim);
    const base25 = achado[2].replace(/\s+/g, '');
    if (achado[1] === 'defineProperties') {
      const pares25 = [...bruto25.matchAll(/([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*\{\s*(?:value\s*:\s*|get\s*:\s*(?:\(\s*\)\s*=>\s*|function\s*\(\s*\)\s*\{\s*return\s+))([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g)];
      for (const par25 of pares25) {
        definicoes.push({ nome: `${base25}.${par25[1]}`, inicio: achado.index, fim: extraido25.fim, destino: par25[2] });
      }
    } else {
      const chave25 = bruto25.match(/,\s*(['"`])([A-Za-z_$][A-Za-z0-9_$]*)\1\s*,/);
      const valor25 = bruto25.match(/\bvalue\s*:\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/)
        || bruto25.match(/\bget\s*:\s*(?:\(\s*\)\s*=>\s*|function\s*\(\s*\)\s*\{\s*return\s+)([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/);
      if (chave25 && valor25) {
        definicoes.push({ nome: `${base25}.${chave25[2]}`, inicio: achado.index, fim: extraido25.fim, destino: valor25[1] });
      }
    }
  }
  const padraoPadraoParametro25 = /(?:function\s*\*?\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(([^()]*)\)|(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s*)?\(([^()]*)\)\s*=>)/g;
  while ((achado = padraoPadraoParametro25.exec(mascarada)) !== null) {
    const pai25 = achado[1] || achado[3];
    const parametros25 = achado[2] || achado[4] || '';
    for (const parte25 of parametros25.split(',')) {
      const padrao25 = parte25.trim().match(/^([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)$/);
      if (!padrao25) continue;
      definicoes.push({ nome: `${pai25}.${padrao25[1]}`, inicio: achado.index, fim: achado.index + achado[0].length, destino: padrao25[2] });
    }
  }


  // Forma indireta por efeito geral, volta 26: atribuicao cujo
  // lado direito carrega decisor conhecido como valor, em Proxy
  // get, eval, import dinamico, getter de instancia com retorno
  // indireto, spread de objeto, at com indice, find com Boolean,
  // Map values com spread e vizinhas de acesso, tem entrada
  // propria com destino nomeado. Recipiente que guarda decisor,
  // array, objeto, Map, Set e Proxy, contamina o acesso seguinte.
  // Funcao pura continua nao liberador pela classificacao do
  // corpo, decisor escondido nunca ausente nem nao liberador.
  const nomesConhecidos26 = new Set(definicoes.filter((item) => !item.anonima)
    .map((item) => item.nome.split('.').pop()));
  const recipientes26 = new Map();
  const atribuicoes26 = [];
  const padraoAtribuicao26 = /(?:^|[;\n{}])\s*(?:(?:const|let|var)\s+)?([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*=(?!=|>)((?:[^;\n]|\n(?!\s*(?:const|let|var|function|class|return|if|for|while|module\.exports|exports\.)))+)/g;
  while ((achado = padraoAtribuicao26.exec(mascarada)) !== null) {
    if (/^(?:const|let|var)$/.test(achado[1])) continue;
    const rhs26 = achado[2].trim();
    if (!rhs26 || /^(?:async\s*)?(?:function\b|\([^()]*\)\s*=>|[A-Za-z_$][A-Za-z0-9_$]*\s*=>)/.test(rhs26)) continue;
    atribuicoes26.push({ nome: achado[1], rhs: rhs26, inicio: achado.index, fim: achado.index + achado[0].length });
  }
  const decisorComoValor26 = (rhs) => {
    const candidatos = [...rhs.matchAll(/(?<![A-Za-z0-9_$])([A-Za-z_$][A-Za-z0-9_$]*)/g)]
      .map((item) => item[1])
      .filter((nome) => nomesConhecidos26.has(nome));
    for (const nome of candidatos) {
      const usos = [...rhs.matchAll(new RegExp(`(?<![A-Za-z0-9_$])${nome}(?![A-Za-z0-9_$])`, 'g'))];
      const comoValor = usos.some((uso) => {
        const depois = rhs.slice(uso.index + nome.length).trimStart();
        return !depois.startsWith('(');
      });
      if (comoValor) return nome;
    }
    return null;
  };
  for (let volta26 = 0; volta26 < 3; volta26 += 1) {
    for (const atribuicao26 of atribuicoes26) {
      const decisor26 = decisorComoValor26(atribuicao26.rhs);
      const recipiente26 = [...recipientes26.entries()]
        .find(([nome]) => new RegExp(`(?<![A-Za-z0-9_$])${nome}(?![A-Za-z0-9_$])`).test(atribuicao26.rhs));
      const destino26 = decisor26 || (recipiente26 ? recipiente26[1] : null);
      if (destino26 && !recipientes26.has(atribuicao26.nome.split('.').pop())) {
        recipientes26.set(atribuicao26.nome.split('.').pop(), destino26);
      }
    }
  }
  for (const atribuicao26 of atribuicoes26) {
    const rhs26 = atribuicao26.rhs;
    const decisor26 = decisorComoValor26(rhs26);
    const recipiente26 = [...recipientes26.entries()]
      .find(([nome]) => nome !== atribuicao26.nome.split('.').pop()
        && new RegExp(`(?<![A-Za-z0-9_$])${nome}(?![A-Za-z0-9_$])`).test(rhs26));
    const formaIndireta26 = /\bnew\s+Proxy\s*\(/.test(rhs26)
      || /\beval\s*\(/.test(rhs26)
      || /\bimport\s*\(/.test(rhs26)
      || /\bnew\s+[A-Z][A-Za-z0-9_$]*\s*\([^)]*\)\s*(?:\.[A-Za-z_$][A-Za-z0-9_$]*|\[)/.test(rhs26)
      || /\{\s*\.\.\./.test(rhs26)
      || /\.\s*at\s*\(/.test(rhs26)
      || /\.\s*(?:find|filter|slice|splice|pop|shift|reverse|values|keys|entries)\s*\(/.test(rhs26)
      || /\[\s*\.\.\./.test(rhs26)
      || /\bObject\s*\.\s*(?:values|entries|getOwnPropertyDescriptor|assign|create)\s*\(/.test(rhs26)
      || /\bReflect\s*\.\s*(?:get|apply|construct)\s*\(/.test(rhs26)
      || /\.\s*(?:get|next)\s*\(/.test(rhs26)
      || /\?\./.test(rhs26);
    const acessoRecipiente26 = rhs26.match(/([A-Za-z_$][A-Za-z0-9_$]*)\??\.([A-Za-z_$][A-Za-z0-9_$]*)/);
    const destinoAcesso26 = acessoRecipiente26 && recipientes26.has(acessoRecipiente26[1])
      ? `${acessoRecipiente26[1]}.${acessoRecipiente26[2]}` : null;
    const destino26 = destinoAcesso26 || decisor26 || (recipiente26 ? recipiente26[1] : null)
      || (/\beval\s*\(/.test(rhs26) ? 'eval' : null)
      || (/\bimport\s*\(/.test(rhs26) ? 'import' : null)
      || (/\bnew\s+Proxy\s*\(/.test(rhs26) ? 'Proxy' : null)
      || (/\bnew\s+([A-Z][A-Za-z0-9_$]*)\s*\(/.test(rhs26)
        ? rhs26.match(/\bnew\s+([A-Z][A-Za-z0-9_$]*)\s*\(/)[1] : null);
    if (!destino26) continue;
    if (!decisor26 && !formaIndireta26 && !recipiente26) continue;
    if (atribuicao26.nome.split('.').pop() === destino26 && !formaIndireta26) continue;
    definicoes.push({
      nome: atribuicao26.nome,
      inicio: atribuicao26.inicio,
      fim: atribuicao26.fim,
      destino: destino26,
    });
  }
  const unicas = new Map();
  for (const definicao of definicoes) {
    const chave = `${definicao.inicio}:${definicao.nome}`;
    if (!unicas.has(chave) || definicao.fim > unicas.get(chave).fim
      || (definicao.fim === unicas.get(chave).fim && String(definicao.destino || '').length > String(unicas.get(chave).destino || '').length)) unicas.set(chave, definicao);
  }
  const todas = [...unicas.values()];
  // Anonima que e a mesma funcao ja nomeada por atribuicao,
  // declaracao, metodo ou propriedade nao duplica entrada. Seta
  // anonima de callback, sem nomeada com o mesmo corpo, fica com
  // contexto proprio por linha.
  const semDuplicadaNomeada = todas.filter((definicao, indice) => !todas.some((outra, outroIndice) => outroIndice !== indice
    && !outra.anonima && !definicao.anonima
    && ((outra.nome.endsWith(`.${definicao.nome}`) && outra.inicio <= definicao.inicio && outra.fim >= definicao.fim)
      || (outra.nome.endsWith(`.${definicao.nome}`) && outra.destino && definicao.destino
        && outra.destino === definicao.destino
        && outra.inicio <= definicao.fim && definicao.inicio <= outra.fim)
)
    && outra.nome !== definicao.nome
    && !(outra.nome === `module.${definicao.nome}` || definicao.nome === `module.${outra.nome}`))
    && !todas.some((outra, outroIndice) => outroIndice !== indice
    && outra.nome === definicao.nome && !outra.anonima && !definicao.anonima
    && outra.inicio <= definicao.inicio && outra.fim >= definicao.fim
    && (outra.inicio < definicao.inicio || outra.fim > definicao.fim
      || (outra.inicio === definicao.inicio && outra.fim === definicao.fim && outroIndice < indice))));
  const filtradas21 = semDuplicadaNomeada.filter((definicao) => !definicao.anonima
    || !semDuplicadaNomeada.some((outra) => outra !== definicao && !outra.anonima
      && (outra.inicio === definicao.inicio
        || (outra.inicio <= definicao.inicio && outra.fim >= definicao.fim
          && (outra.fim - outra.inicio) - (definicao.fim - definicao.inicio) < 120))))
    .sort((a, b) => a.inicio - b.inicio);
  // Contexto unico, volta 21: switch, callback repetido e
  // retornada repetida nao duplicam contexto. Primeira ocorrencia
  // mantem o nome, seguinte ganha sufixo de ocorrencia.
  const semDuplicadaIndireta21 = filtradas21.filter((definicao, indice) => !filtradas21.some((outra, outroIndice) => outroIndice < indice
    && outra.nome === definicao.nome
    && outra.destino && definicao.destino && outra.destino === definicao.destino
    && outra.inicio <= definicao.fim && definicao.inicio <= outra.fim));
  filtradas21.length = 0;
  filtradas21.push(...semDuplicadaIndireta21);
  const contagemContexto21 = new Map();
  for (const definicao of filtradas21) {
    const ocorrencia21 = (contagemContexto21.get(definicao.nome) || 0) + 1;
    contagemContexto21.set(definicao.nome, ocorrencia21);
    if (ocorrencia21 > 1) definicao.nome = `${definicao.nome}.${ocorrencia21}`;
  }
  return filtradas21;
}
const cacheContextoEm23 = new WeakMap();
function contextoEm(definicoes, indice) {
  const lista = definicoes || [];
  let cache = cacheContextoEm23.get(lista);
  if (!cache) {
    cache = {
      ordenadas: [...lista].sort((a, b) => a.inicio - b.inicio),
      porIndice: new Map(),
    };
    cacheContextoEm23.set(lista, cache);
  }
  if (cache.porIndice.has(indice)) return cache.porIndice.get(indice);
  let baixo = 0;
  let alto = cache.ordenadas.length - 1;
  let posicao = -1;
  while (baixo <= alto) {
    const meio = (baixo + alto) >> 1;
    if (cache.ordenadas[meio].inicio <= indice) { posicao = meio; baixo = meio + 1; }
    else alto = meio - 1;
  }
  let dentro = null;
  for (let i = posicao; i >= 0; i -= 1) {
    const item = cache.ordenadas[i];
    if (indice >= item.inicio && indice < item.fim
      && (!dentro || (item.fim - item.inicio) < (dentro.fim - dentro.inicio))) dentro = item;
  }
  const contexto = dentro ? dentro.nome : 'topo';
  cache.porIndice.set(indice, contexto);
  return contexto;
}


const FUNCOES_LEITURA = new Set([
  'agoraIso', 'numero', 'inteiro', 'centavos', 'divisaoSegura', 'arredondar',
  'idEstavel', 'normalizarDigitosUnicode', 'normalizarConfundiveis',
  'normalizarTexto', 'tokensSegmentoUrl', 'tokensCaminho', 'baseTokenCaminho',
  'partesChave', 'chaveCompacta', 'escaparCsv', 'parseCsv', 'paraCsv', 'reais',
  'normalizarNomeColuna', 'campo', 'somar', 'resumir', 'metricasValidas',
  'lerJson', 'gravarJson', 'lerJsonl', 'anexarJsonl', 'garantirDir',
  'radicalWake', 'radicalTracking', 'tokensStatusTracking',
  'chaveWakeCompacta', 'chaveTrackingCompacta', 'tipoWakeNormalizado',
  'nomeEventoCanonico', 'distanciaEdicao', 'identidadeCompacta',
  'tokensIdentidade', 'medirCategoria', 'contarTextos', 'pularTexto',
  'pularRegex', 'extrairBalanceado', 'ehInicioRegex', 'contextoAntes',
]);
const DONO_POR_ARQUIVO = {
  'utils.js': 'Kael, segredo e URL',
  'adapters.js': 'Kael, coletor',
  'analise.js': 'Kael, tracking e analise',
  'operacao.js': 'Kael, wake fila registro autocriacao',
  'index.js': 'Kael, integracao e ronda',
  'falso-positivo.js': 'Kael, medicao de falso positivo',
  'registro-conjuntos.js': 'Kael, registro de regras',
  'store.js': 'Kael, armazenamento local',
};

const cacheLinhas23 = new Map();
function linhaDe(fonte, indice) {
  let inicios = cacheLinhas23.get(fonte);
  if (!inicios) {
    inicios = [0];
    for (let i = 0; i < fonte.length; i += 1) {
      if (fonte[i] === '\n') inicios.push(i + 1);
    }
    if (cacheLinhas23.size >= 4) cacheLinhas23.clear();
    cacheLinhas23.set(fonte, inicios);
  }
  let baixo = 0;
  let alto = inicios.length - 1;
  while (baixo <= alto) {
    const meio = (baixo + alto) >> 1;
    if (inicios[meio] <= indice) baixo = meio + 1;
    else alto = meio - 1;
  }
  return alto + 1;
}

function contextoFuncao(fonte, indice) {
  const antes = fonte.slice(0, indice);
  const funcoes = [...antes.matchAll(/function\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g)];
  const setas = [...antes.matchAll(/(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][A-Za-z0-9_$]*)\s*=>/g)];
  const ultimaFuncao = funcoes.length ? funcoes[funcoes.length - 1] : null;
  const ultimaSeta = setas.length ? setas[setas.length - 1] : null;
  if (ultimaSeta && (!ultimaFuncao || ultimaSeta.index > ultimaFuncao.index)) return ultimaSeta[1];
  return ultimaFuncao ? ultimaFuncao[1] : 'topo';
}

function classificar(tipo, trecho, contexto, fonteAntes = '', arquivo = '') {
  if (arquivo === 'registro-conjuntos.js') return { classificacao: 'registro', motivo: 'conjunto de varredura e registro, nao libera valor no produto' };
  if (contexto === 'COMPLEMENTO_CATEGORIA_POR_TOKEN') return { classificacao: 'derivado_de_liberador', motivo: 'mapa derivado de COMPLEMENTOS_BENIGNOS_CATEGORIA, decide complemento benigno por categoria igual a origem' };
  if (tipo === 'set' || tipo === 'map' || tipo === 'weakset' || tipo === 'weakmap') {
    const interno = trecho.slice(trecho.indexOf('(') + 1, -1).trim();
    if (!interno) {
      return { classificacao: 'derivado_de_liberador', motivo: `conjunto ou mapa vazio de runtime em ${contexto} preenchido depois decide dedup, silencio, duplicada, importacao ou agrupamento, nunca nao liberador escondido` };
    }
    // Derivado que decide liberacao, volta 16: espalhamento, map,
    // flatMap, filter ou Object.entries de constante liberadora, e
    // conjunto montado de lado de grupo estrutural, e liberador
    // derivado, nunca nao liberador de runtime.
    if (/[A-Z][A-Z0-9_]{2,}/.test(interno)
      || /Object\.(?:entries|keys|values)\s*\(/.test(interno)
      || /^(?:ladoA|ladoB|seguintes)$/.test(interno)
      || (/(?:GRUPOS_ESTRUTURAIS_SEGREDO|ROTAS_PUBLICAS_EXATAS)/.test(fonteAntes.slice(-300))
        && /^(?:ladoA|ladoB)$/.test(interno))) {
      return { classificacao: 'derivado_de_liberador', motivo: 'derivado de constante ou grupo liberador registrado, decide liberacao igual a origem' };
    }
    if (contarTextos(interno) > 0 && !/\.map\s*\(/.test(interno)) {
      return { classificacao: 'liberador', motivo: 'lista literal de texto decide liberacao, bloqueio ou mapeamento' };
    }
    if (/\.split\s*\(/.test(interno) && contarTextos(interno) > 0) {
      return { classificacao: 'liberador', motivo: 'texto literal dividido em conjunto liberador' };
    }
    return { classificacao: 'derivado_de_liberador', motivo: `conjunto de runtime em ${contexto} decide dedup, silencio, duplicada, importacao ou agrupamento, nunca nao liberador escondido` };
  }
  if (contexto === 'EXCECOES_PROVADAS' || contexto === 'CONSTANTES_LIBERADORAS_REGISTRADAS') {
    return { classificacao: 'registro', motivo: 'registro de excecoes e constantes, nao libera valor por si' };
  }
  return { classificacao: 'liberador', motivo: 'lista ou objeto literal decide liberacao, bloqueio ou mapeamento' };
}

function classificarRegra(tipo, trecho, contexto, arquivo, nomesDefinidos = new Set(), destinoDireto = null) {
  if (arquivo === 'registro-conjuntos.js') {
    return { classificacao: 'registro', motivo: `regra de varredura e registro em ${contexto}, nao libera valor no produto, decide o que entra no registro e por isso esta registrada` };
  }
  if (contexto === 'EXCECOES_PROVADAS' || contexto === 'CONSTANTES_LIBERADORAS_REGISTRADAS') {
    return { classificacao: 'registro', motivo: 'registro de excecoes e constantes, nao libera valor por si' };
  }
  const funcao = String(contexto).split('.')[0];
  if (tipo === 'funcao') {
    // Funcao inteira, volta 17: nao liberador so transformacao
    // pura sem condicional, comparacao, regex, conjunto ou
    // metodo de decisao no corpo inteiro, sem trecho limitado.
    // Efeito de retorno, volta 19: retorno de comparacao, Array
    // isArray, Number isInteger, includes call, hasOwn, in,
    // Reflect e qualquer chamada no corpo e decisao ou delegacao,
    // em funcao expressao, seta, declaracao, metodo, getter,
    // setter, async, gerador e privado. Pura sem decisao e sem
    // chamada, como somarUm, continua nao liberador com prova.
    const trechoSemSeta = String(trecho).replace(/=>/g, ' ');
    const delegacaoForma20 = String(trecho).match(/=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\.\s*(?:bind|call|apply)\s*\(/)
      || String(trecho).match(/=\s*\[\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*\]\s*\[/)
      || String(trecho).match(/=\s*new\s+Proxy\s*\(\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/)
      || String(trecho).match(/(?:&&|\|\||\?\?)\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/)
      || String(trecho).match(/=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:\.\s*[A-Za-z_$][A-Za-z0-9_$]*|\[)/)
      || String(trecho).match(/\{[^}]*\}\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/)
      || String(trecho).match(/\[\s*\[\s*[A-Za-z_$][A-Za-z0-9_$]*\s*\]\s*\]\s*=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/)
      || String(trecho).match(/=\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)\s*(?:;|$)/);
    // Efeito de retorno, volta 23: funcao, metodo, getter,
    // IIFE, gerador e async que retornam, produzem com yield ou
    // corpo de seta e identificador ou membro cujo nome final e
    // funcao definida conhecida sao derivado de liberador, nunca
    // nao liberador. Pura que so transforma parametro continua
    // nao liberador abaixo.
    const destinosRetorno23 = [...String(trecho).matchAll(/\b(?:return|yield)\s+([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)|=>\s*\(?\s*([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*)/g)]
      .map((achadoRetorno) => achadoRetorno[1] || achadoRetorno[2])
      .filter((nome) => nome && nome !== String(contexto).split('.').pop()
        && nomesDefinidos.has(nome.split('.').pop()));
    if (destinosRetorno23.length) {
      return { classificacao: 'derivado_de_liberador', motivo: `funcao em ${contexto} retorna, produz ou corpo de seta e decisor registrado ${[...new Set(destinosRetorno23)].join(', ')}, derivado por efeito de retorno` };
    }
    if (destinoDireto || delegacaoForma20) {
      return { classificacao: 'derivado_de_liberador', motivo: `funcao em ${contexto} delega decisao para regra registrada ${destinoDireto || delegacaoForma20[1]}, derivado com destino nomeado por bind, call, apply, indice, chave, logico, ou, atribuicao separada, desestruturacao aninhada, chave dinamica, Symbol ou Proxy` };
    }
    if (/[A-Z][A-Z0-9_]{2,}|\.has\s*\(|\.includes(?:\.call)?\s*\(|\.startsWith\s*\(|\.endsWith\s*\(|\.test\s*\(|===|!==|==|!=|>=|<=|(?<![-=<>])>(?![=>])|(?<![-=<>])<(?![=>])|\bif\s*\(|\bwhile\s*\(|\?|new\s+(?:Set|Map|WeakSet|WeakMap|RegExp)|\.some\s*\(|\.every\s*\(|\.find\s*\(|\.filter\s*\(|\.match\s*\(|\.replace\s*\(|\.split\s*\(|\.search\s*\(|\.exec\s*\(|\.indexOf\s*\(|\.get\s*\(|\.set\s*\(|\.add\s*\(|\.push\s*\(|\bin\s+[A-Za-z_$]|\binstanceof\b|Object\.hasOwn\s*\(|hasOwnProperty|Reflect\.|Array\.isArray\s*\(|Number\.(?:isInteger|isFinite|isNaN)\s*\(|&&|\|\||!\s*[A-Za-z_$(]/.test(trechoSemSeta)) {
      return { classificacao: 'derivado_de_liberador', motivo: `funcao inteira em ${contexto} contem regra ou retorno que decide liberacao, bloqueio, dedup, silencio, duplicada ou importacao` };
    }
    const destinosChamada = [...String(trecho).matchAll(/(?<![A-Za-z0-9_$.])([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g)]
      .map((achado) => achado[1])
      .filter((nome) => nome !== String(contexto).split('.').pop()
        && (nomesDefinidos.has(nome) || FUNCOES_LEITURA.has(nome)));
    if (destinosChamada.length) {
      return { classificacao: 'derivado_de_liberador', motivo: `funcao em ${contexto} delega decisao para regra registrada ${[...new Set(destinosChamada)].join(', ')}, derivado com destino nomeado` };
    }
    if (/(?<![A-Za-z0-9_$])(?:[A-Za-z_$][A-Za-z0-9_$]*\.)*[A-Za-z_$][A-Za-z0-9_$]*\s*\(/.test(
      trechoSemSeta.replace(/^(?:const|let|var)\s+[A-Za-z_$][A-Za-z0-9_$]*\s*=\s*/, '')
        .replace(/^(?:async\s*)?function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\([^)]*\)/, '')
        .replace(/^[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*\s*=\s*(?:async\s*)?(?:function\s*\*?\s*(?:[A-Za-z_$][A-Za-z0-9_$]*)?\s*\([^)]*\)|\([^)]*\))?/, '')
        .replace(/^(?:async\s+|static\s+|get\s+|set\s+|\*\s*)*#?[A-Za-z_$][A-Za-z0-9_$]*\s*\([^)]*\)/, '')
        .replace(/^\([^)]*\)/, ''),
    )) {
      return { classificacao: 'derivado_de_liberador', motivo: `funcao em ${contexto} retorna ou executa chamada que decide ou delega decisao, derivado por efeito de retorno` };
    }
    // Delegacao por efeito, volta 18: funcao que so repassa para
    // regra registrada, como mesmaIdentidadeQueCriador negando
    // auditorProvaDiferente, normalizarNomeColunaCsv repassando
    // para normalizarNomeColuna e inteiro repassando para numero,
    // e derivado com destino nomeado, nunca nao liberador.
    const destinosDelegacao = [...String(trecho).matchAll(/(?<![A-Za-z0-9_$.])([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g)]
      .map((achado) => achado[1])
      .filter((nome) => nome !== String(contexto).split('.').pop()
        && (nomesDefinidos.has(nome) || FUNCOES_LEITURA.has(nome)));
    if (destinosDelegacao.length) {
      return { classificacao: 'derivado_de_liberador', motivo: `funcao em ${contexto} delega decisao para regra registrada ${[...new Set(destinosDelegacao)].join(', ')}, derivado com destino nomeado` };
    }
    if (/contem|provad|sensivel|valid|exigir|classific|detect|vigia|avaliar|decid|aprov|promov|audit|testar|importar|normalizarMetrica|relatorio|fila|registro|autocriacao|wake|tracking|segredo|url|chave|estado|metrica|receita|gasto/i.test(contexto)) {
      return { classificacao: 'liberador', motivo: `funcao de decisao em ${contexto} decide liberacao, bloqueio, mapeamento ou forma` };
    }
    return { classificacao: 'nao_liberador', motivo: `funcao pura em ${contexto} sem condicional, comparacao, regex ou conjunto no corpo inteiro, so transforma valor ja decidido` };
  }
  if (FUNCOES_LEITURA.has(funcao)) {
    return { classificacao: 'derivado_de_liberador', motivo: `${tipo} em funcao de leitura ${funcao} decide magnitude, forma, mapeamento ou importacao, nunca escondida como nao liberadora` };
  }
  const motivoPorTipo = {
    regex: 'regex decide forma, tokenizacao, liberacao ou bloqueio',
    teste_regex: 'chamada test de regex decide liberacao, bloqueio ou forma',
    comparacao_texto: 'comparacao de texto decide liberacao, bloqueio, mapeamento ou estado',
    caso_texto: 'caso de switch com texto decide mapeamento ou liberacao',
    includes_texto: 'includes, startsWith ou endsWith decide liberacao, bloqueio ou forma',
    condicao: 'condicao com texto, regex, includes ou comparacao decide liberacao, bloqueio ou mapeamento',
    ternario: 'ternario decide valor, liberacao, bloqueio ou mapeamento conforme condicao registrada',
    objeto_geral: 'objeto literal fora de constante decide liberacao, bloqueio, mapeamento ou forma',
    condicao_numerica: 'condicao numerica decide tamanho, contagem, duplicada, silencio ou importacao, registrada mesmo sem texto',
    regex_dinamica: 'regex dinamica com padrao ou montagem registrada decide casamento, liberacao ou bloqueio',
    metodo_decisao: 'metodo de decisao has, get, indexOf, match, some, every, find ou filter decide liberacao, bloqueio, dedup ou importacao',
    preenchimento_runtime: 'preenchimento de runtime add, set, push ou unshift decide dedup, silencio, duplicada ou agrupamento',
    from_entries: 'Object.fromEntries monta mapa de decisao que decide liberacao, bloqueio ou importacao',
    comparacao_indireta: 'comparacao indireta, variavel ou concatenada, decide liberacao, bloqueio, duplicada ou importacao',
    caso_outro: 'caso de switch decide ramo de liberacao, bloqueio ou importacao',
    atribuicao_runtime: 'atribuicao em objeto ou indice monta estado que decide dedup, duplicada, silencio ou importacao',
    operador_in: 'operador in ou instanceof decide pertencimento, identidade ou liberacao',
    metodo_decisao: 'metodo de decisao has, get, indexOf, match, some, every, find, filter, hasOwn, hasOwnProperty ou Reflect decide liberacao, bloqueio, dedup ou importacao',
  };
  return { classificacao: 'liberador', motivo: `${motivoPorTipo[tipo] || 'regra decide liberacao'} em ${contexto}` };
}

function coletarTrechos(fonte) {
  const trechos = [];
  let i = 0;
  while (i < fonte.length) {
    const c = fonte[i];
    if (c === "'" || c === '"' || c === '`') {
      const fim = pularTexto(fonte, i);
      trechos.push({ tipo: 'texto', indice: i, fim, trecho: fonte.slice(i, fim) });
      i = fim;
      continue;
    }
    if (c === '/' && fonte[i + 1] === '/') {
      const fimLinha = fonte.indexOf('\n', i);
      const fim = fimLinha === -1 ? fonte.length : fimLinha;
      trechos.push({ tipo: 'comentario', indice: i, fim, trecho: fonte.slice(i, fim) });
      i = fim;
      continue;
    }
    if (c === '/' && fonte[i + 1] === '*') {
      const fimBloco = fonte.indexOf('*/', i + 2);
      const fim = fimBloco === -1 ? fonte.length : fimBloco + 2;
      trechos.push({ tipo: 'comentario', indice: i, fim, trecho: fonte.slice(i, fim) });
      i = fim;
      continue;
    }
    if (c === '/' && ehInicioRegex(fonte, i)) {
      const fim = pularRegex(fonte, i);
      if (fim > i + 1) trechos.push({ tipo: 'regex', indice: i, fim, trecho: fonte.slice(i, fim) });
      i = Math.max(fim, i + 1);
      continue;
    }
    i += 1;
  }
  return trechos;
}

function mascarar(fonte, trechos) {
  const chars = fonte.split('');
  for (const trecho of trechos) {
    for (let i = trecho.indice; i < trecho.fim; i += 1) {
      if (chars[i] !== '\n') chars[i] = ' ';
    }
  }
  return chars.join('');
}

function varrerArquivo(raiz, arquivo) {
  const fonte = fs.readFileSync(path.join(raiz, 'src', arquivo), 'utf8');
  const achados = [];
  let i = 0;
  while (i < fonte.length) {
    const c = fonte[i];
    if (c === "'" || c === '"' || c === '`') { i = pularTexto(fonte, i); continue; }
    if (c === '/' && fonte[i + 1] === '/') {
      const fim = fonte.indexOf('\n', i);
      i = fim === -1 ? fonte.length : fim;
      continue;
    }
    if (c === '/' && fonte[i + 1] === '*') {
      const fim = fonte.indexOf('*/', i + 2);
      i = fim === -1 ? fonte.length : fim + 2;
      continue;
    }
    if (c === '/' && ehInicioRegex(fonte, i)) { i = pularRegex(fonte, i); continue; }
    const novoConjunto = c === 'n' && fonte.startsWith('new', i)
      ? fonte.slice(i, i + 40).match(/^new\s+(Set|Map|WeakSet|WeakMap)\s*\(/) : null;
    if (novoConjunto && !/[A-Za-z0-9_$]/.test(fonte[i - 1] || '')) {
      const abertura = i + novoConjunto[0].length - 1;
      const extraido = extrairBalanceado(fonte, abertura);
      achados.push({
        tipo: novoConjunto[1].toLowerCase(),
        indice: i,
        trecho: fonte.slice(i, extraido.fim),
      });
      i += novoConjunto[0].length;
      continue;
    }
    if (c === '[') {
      const extraido = extrairBalanceado(fonte, i);
      if (contarTextos(extraido.trecho) > 0) {
        achados.push({ tipo: 'lista', indice: i, trecho: extraido.trecho });
      }
      i += 1;
      continue;
    }
    if (c === '{') {
      const antes = fonte.slice(Math.max(0, i - 120), i);
      if (/(?:const|let|var)\s+[A-Za-z_$][A-Za-z0-9_$]*\s*=\s*$/.test(antes)) {
        const extraido = extrairBalanceado(fonte, i);
        if (contarTextos(extraido.trecho) > 0) {
          achados.push({ tipo: 'objeto', indice: i, trecho: extraido.trecho });
        }
      } else if (/(?:=|\(|,|:|\[|return|\?|&&|\|\||=>)\s*$/.test(antes)) {
        const extraido = extrairBalanceado(fonte, i);
        if (contarTextos(extraido.trecho) > 0
          && /(?:[A-Za-z_$][A-Za-z0-9_$]*|'[^']+'|"[^"]+")\s*:/.test(extraido.trecho)) {
          achados.push({ tipo: 'objeto_geral', indice: i, trecho: extraido.trecho });
        }
      }
      i += 1;
      continue;
    }
    i += 1;
  }
  // Regras fora de conjunto literal, volta 17: regex, regex
  // dinamica, test, has, get, indexOf, match, comparacao de texto
  // e indireta, caso, includes, condicao com texto e numerica,
  // ternario, preenchimento de runtime, Object.fromEntries,
  // atribuicao em indice e funcao ou metodo inteiro com contexto
  // proprio, enumeradas sobre fonte mascarada sem texto,
  // comentario e regex, com trecho original para hash.
  const trechos = coletarTrechos(fonte);
  const mascarada = mascarar(fonte, trechos);
  const definicoes = definicoesFuncao(fonte, mascarada);
  for (const trecho of trechos) {
    if (trecho.tipo === 'regex') {
      achados.push({ tipo: 'regex', indice: trecho.indice, trecho: trecho.trecho });
    }
    if (trecho.tipo === 'texto') {
      const antes = fonte.slice(Math.max(0, trecho.indice - 40), trecho.indice);
      const depois = fonte.slice(trecho.fim, trecho.fim + 20);
      if (/(?:===|!==|==|!=)\s*$/.test(antes) || /^\s*(?:===|!==|==|!=)/.test(depois)) {
        achados.push({ tipo: 'comparacao_texto', indice: trecho.indice, trecho: `${antes.trim().slice(-20)} ${trecho.trecho} ${depois.trim().slice(0, 20)}` });
      } else if (/\bcase\s+$/.test(antes)) {
        achados.push({ tipo: 'caso_texto', indice: trecho.indice, trecho: `case ${trecho.trecho}` });
      }
    }
  }
  const buscarMascarada = (regex, tipo, montarTrecho) => {
    let achado;
    const padrao = new RegExp(regex.source, 'g');
    while ((achado = padrao.exec(mascarada)) !== null) {
      achados.push({ tipo, indice: achado.index, trecho: montarTrecho(achado) });
      if (achado[0].length === 0) padrao.lastIndex += 1;
    }
  };
  buscarMascarada(/\.test\s*\(/, 'teste_regex', (achado) => fonte.slice(Math.max(0, achado.index - 60), achado.index + achado[0].length + 40));
  buscarMascarada(/\.(?:includes|startsWith|endsWith)\s*\(/, 'includes_texto', (achado) => {
    const abertura = achado.index + achado[0].length - 1;
    const extraido = extrairBalanceado(fonte, abertura);
    return fonte.slice(Math.max(0, achado.index - 40), extraido.fim);
  });
  const buscarChamada = (regex, tipo) => buscarMascarada(regex, tipo, (achado) => {
    const abertura = achado.index + achado[0].length - 1;
    return fonte.slice(achado.index, extrairBalanceado(fonte, abertura).fim);
  });
  buscarChamada(/\b(?:new\s+)?RegExp\s*\(/, 'regex_dinamica');
  buscarChamada(/\.(?:has|get|indexOf|lastIndexOf|match|matchAll|search|exec|some|every|find|findIndex|filter)\s*\(/, 'metodo_decisao');
  buscarChamada(/\.(?:add|set|push|unshift)\s*\(/, 'preenchimento_runtime');
  buscarChamada(/\bObject\.fromEntries\s*\(/, 'from_entries');
  buscarChamada(/\bObject\.(?:hasOwn|keys|values|entries|getOwnPropertyNames|getOwnPropertyDescriptor)\s*\(/, 'metodo_decisao');
  buscarChamada(/\.hasOwnProperty(?:\.call)?\s*\(/, 'metodo_decisao');
  buscarChamada(/\bReflect\.[A-Za-z_$][A-Za-z0-9_$]*\s*\(/, 'metodo_decisao');
  buscarChamada(/\bArray\.isArray\s*\(/, 'metodo_decisao');
  buscarChamada(/\bNumber\.(?:isInteger|isFinite|isNaN)\s*\(/, 'metodo_decisao');
  buscarChamada(/\.(?:includes|hasOwnProperty|indexOf)\.call\s*\(/, 'metodo_decisao');
  buscarMascarada(/\b[A-Za-z_$][A-Za-z0-9_$]*\s+in\s+[A-Za-z_$][A-Za-z0-9_$]*|\binstanceof\b/, 'operador_in', (achado) => fonte.slice(Math.max(0, achado.index - 40), achado.index + achado[0].length + 40));
  buscarMascarada(/===|!==|==|!=/, 'comparacao_indireta', (achado) => fonte.slice(Math.max(0, achado.index - 60), achado.index + achado[0].length + 60));
  buscarMascarada(/\bcase\s+[^:\n]+:/, 'caso_outro', (achado) => fonte.slice(achado.index, achado.index + achado[0].length));
  for (let indice = achados.length - 1; indice >= 0; indice -= 1) {
    if (achados[indice].tipo !== 'caso_outro') continue;
    if (/['"`]/.test(achados[indice].trecho)) achados.splice(indice, 1);
  }
  buscarMascarada(/(?:^|[;\n{])\s*[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*|\[[^\]]+\])+\s*=(?![=>])/, 'atribuicao_runtime', (achado) => fonte.slice(achado.index, achado.index + achado[0].length + 60));
  buscarMascarada(/\b(?:if|while)\s*\(/, 'condicao', (achado) => {
    const abertura = achado.index + achado[0].length - 1;
    return fonte.slice(achado.index, extrairBalanceado(fonte, abertura).fim);
  });
  // Condicao numerica que decide, volta 17: tamanho de conjunto,
  // contagem e duplicada decidem bloqueio e importacao mesmo sem
  // texto, e entram como condicao_numerica, nunca filtradas fora.
  for (const achado of achados) {
    if (achado.tipo !== 'condicao') continue;
    if (!/['"`]|\.test\s*\(|\.includes\s*\(|\.has\s*\(|\.startsWith\s*\(|\.endsWith\s*\(|===|!==|\/[^\s/]+\/[a-z]*\.test/.test(achado.trecho)) {
      achado.tipo = 'condicao_numerica';
    }
  }
  buscarMascarada(/\?(?![.?])/, 'ternario', (achado) => fonte.slice(Math.max(0, achado.index - 60), achado.index + 80));
  for (const definicao of definicoes) {
    achados.push({ tipo: 'funcao', indice: definicao.inicio, trecho: fonte.slice(definicao.inicio, definicao.fim), contextoDireto: definicao.nome, destinoDireto: definicao.destino });
  }
  achados.sort((a, b) => a.indice - b.indice || a.tipo.localeCompare(b.tipo));
  const nomesDefinidos = new Set(definicoes.map((definicao) => definicao.nome.split('.').pop()));
  const contadores = new Map();
  return achados.map((achado) => {
    const contexto = achado.contextoDireto
      || (['set', 'map', 'weakset', 'weakmap', 'lista', 'objeto'].includes(achado.tipo)
        ? contextoAntes(fonte, achado.indice, definicoes)
        : contextoEm(definicoes, achado.indice));
    const chaveContador = `${contexto}:${achado.tipo}`;
    const ordinal = (contadores.get(chaveContador) || 0) + 1;
    contadores.set(chaveContador, ordinal);
    const normalizado = achado.trecho.replace(/\s+/g, ' ').trim();
    const linha = linhaDe(fonte, achado.indice);
    const { classificacao, motivo } = ['set', 'map', 'weakset', 'weakmap', 'lista', 'objeto', 'objeto_geral'].includes(achado.tipo)
      ? (achado.tipo === 'objeto_geral'
        ? classificarRegra(achado.tipo, achado.trecho, contexto, arquivo, nomesDefinidos, achado.destinoDireto || null)
        : classificar(achado.tipo, achado.trecho, contexto, fonte.slice(Math.max(0, achado.indice - 300), achado.indice), arquivo))
      : classificarRegra(achado.tipo, achado.trecho, contexto, arquivo, nomesDefinidos, achado.destinoDireto || null);
    const area = arquivo.replace('.js', '');
    return {
      id: `src/${arquivo}:${contexto}:${achado.tipo}:${ordinal}`,
      arquivo: `src/${arquivo}`,
      linha,
      contexto,
      tipo: achado.tipo,
      classificacao,
      escopo: `${arquivo}:${linha} em ${contexto}, tipo ${achado.tipo}`,
      dono: DONO_POR_ARQUIVO[arquivo] || 'Kael',
      prova: `varredura volta 26 de ${achado.tipo} em src/${arquivo}:${linha} contexto ${contexto}, hash do trecho conferivel`,
      teste: `tests/frente-b-volta25.test.js registro de regra efetiva ${area} ${achado.tipo}`,
      contagem_textos: contarTextos(achado.trecho),
      hash_sha256: crypto.createHash('sha256').update(normalizado).digest('hex'),
      motivo,
    };
  });
}

function varrerConjuntos(raizBruta) {
  const raiz = raizBruta || path.join(__dirname, '..');
  const arquivos = fs.readdirSync(path.join(raiz, 'src'))
    .filter((nome) => nome.endsWith('.js')).sort();
  const conjuntos = arquivos.flatMap((arquivo) => varrerArquivo(raiz, arquivo));
  // Contexto unico tambem no codigo real, volta 24: funcao
  // com mesmo contexto em arquivos diferentes ganha sufixo de
  // arquivo, e se ainda duplicar, sufixo de linha. Contexto,
  // id, escopo e prova mudam juntos, sinteto de um arquivo
  // mantem nome exato.
  const funcoesPorContexto24 = new Map();
  for (const item24 of conjuntos) {
    const chaveContexto25 = `${item24.tipo}|${item24.contexto}`;
    if (!funcoesPorContexto24.has(chaveContexto25)) funcoesPorContexto24.set(chaveContexto25, []);
    funcoesPorContexto24.get(chaveContexto25).push(item24);
  }
  for (const [chaveContexto25, itens24] of funcoesPorContexto24) {
    const contexto24 = itens24[0].contexto;
    if (itens24.length < 2) continue;
    const arquivos24 = new Set(itens24.map((item24) => item24.arquivo));
    for (const item24 of itens24.slice(1)) {
      const area24 = item24.arquivo.replace('src/', '').replace('.js', '');
      let novoContexto24 = arquivos24.size > 1 ? `${contexto24}@${area24}` : contexto24;
      const duplicados24 = itens24.filter((outro24) => outro24 !== item24
        && (arquivos24.size > 1 ? outro24.arquivo === item24.arquivo : true));
      if (duplicados24.length) novoContexto24 = `${novoContexto24}:${item24.linha}`;
      const ordinal25 = item24.id.split(':').pop();
      if (itens24.some((outro24) => outro24 !== item24 && outro24.linha === item24.linha
        && outro24.arquivo === item24.arquivo)) novoContexto24 = `${novoContexto24}:${ordinal25}`;
      item24.contexto = novoContexto24;
      item24.id = item24.id.replace(`:${contexto24}:`, `:${novoContexto24}:`);
      item24.escopo = item24.escopo.replace(` em ${contexto24},`, ` em ${novoContexto24},`);
      item24.prova = item24.prova.replace(` contexto ${contexto24},`, ` contexto ${novoContexto24},`);
    }
  }
  const contar = (classificacao) => conjuntos.filter((item) => item.classificacao === classificacao).length;
  const porTipo = {};
  for (const item of conjuntos) porTipo[item.tipo] = (porTipo[item.tipo] || 0) + 1;
  return {
    versao: 'volta 26, 18/12/2026',
    escopo_provado: 'src/*.js por efeito de decisao nas formas enumeradas: conjunto, lista, mapa, weakset, weakmap, objeto, objeto_geral, conjunto e mapa de runtime preenchidos depois, regex, regex_dinamica, teste_regex, metodo_decisao com has get indexOf match hasOwn hasOwnProperty Reflect, operador_in, comparacao_texto, comparacao_indireta, caso_texto, caso_outro, includes_texto, condicao, condicao_numerica, ternario, preenchimento_runtime, from_entries, atribuicao_runtime, delegacao com destino nomeado por bind, call, apply, indice, chave, logico, ou, atribuicao separada, desestruturacao aninhada, chave dinamica, Symbol e Proxy, optional chaining, spread de objeto e array, defineProperty e defineProperties com value e get, Object.assign, operador virgula em atribuicao e retorno, atribuicao logica composta, module.exports e exports com objeto, shorthand, spread, propriedade e seta, metodo computado, callback com contexto proprio, desestruturacao de array e objeto, ternario de funcoes, funcao retornada por fabrica, bracket com chave, Map get encadeado, retorno de fabrica que retorna decisor, exports nome exato, swap por desestruturacao de array em atribuicao, Set values next value e spread de Set com indice, contexto unico em switch, funcao e codigo real entre arquivos, WeakMap get encadeado e por variavel com set, Map por variavel com get, gerador com yield e next value direto e por iterador, defineProperty e defineProperties em exports e module.exports com value e get, spread de array literal e de variavel com indice, array literal com indice, decisor como valor padrao de parametro nunca nao liberador, contexto unico provado por tipo em todos os tipos, getter, async ou metodo inteiro com contexto proprio, atribuicao cujo lado direito carrega decisor conhecido como valor ou recipiente que guarda decisor em Proxy get, eval, import dinamico, getter de instancia com retorno indireto, spread de objeto, at com indice, find e filter com Boolean, Map values com spread, Reflect get e Object values, decisor escondido nunca ausente nem nao liberador, funcao pura nao liberador quando provado, contexto unico por tipo remedido',
    total: conjuntos.length,
    liberadores: contar('liberador'),
    derivados_de_liberador: contar('derivado_de_liberador'),
    nao_liberadores: contar('nao_liberador'),
    registros: contar('registro'),
    por_tipo: porTipo,
    conjuntos,
  };
}

if (require.main === module) {
  const raiz = path.join(__dirname, '..');
  const registro = varrerConjuntos(raiz);
  fs.writeFileSync(
    path.join(raiz, 'docs/REGISTRO-CONJUNTOS.json'),
    `${JSON.stringify(registro, null, 2)}\n`,
  );
  console.log(JSON.stringify({
    total: registro.total,
    liberadores: registro.liberadores,
    derivados_de_liberador: registro.derivados_de_liberador,
    nao_liberadores: registro.nao_liberadores,
    registros: registro.registros,
    por_tipo: registro.por_tipo,
  }));
}

module.exports = { varrerConjuntos };
