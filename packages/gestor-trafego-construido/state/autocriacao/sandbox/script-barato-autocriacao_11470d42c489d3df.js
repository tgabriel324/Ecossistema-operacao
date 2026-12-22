'use strict';
const { textoContemSegredo, contemSegredo, normalizarTexto } = require("/home/hatch/workspace/gestor-trafego-agente/src/utils.js");
const causa = "tracking_sem_origem";
const categoria = "tracking";
const casosReferencia = [{"texto":"tracking sem evento compra","esperado":"bloquear"},{"texto":"evento compra sem origem detectado","esperado":"bloquear"},{"texto":"tracking com evento compra registrado","esperado":"passar"},{"texto":"evento compra registrado conferido","esperado":"passar"},{"texto":"status normal","esperado":"passar"}];
function detectorCausa(texto) {
  const normalizado = normalizarTexto(texto || "");
  const tokens = normalizado.split(/[^a-z0-9]+/).filter(Boolean);
  if (categoria === "identificador") return Boolean(texto) && (textoContemSegredo(texto) || Boolean(contemSegredo({ texto })));
  const grave = tokens.some((t) => ["erro", "erros", "falha", "falhas", "grave", "critico", "urgente", "bloqueada", "bloqueado", "duplicada", "duplicado", "divergente", "detectada", "detectado", "fraca", "ausente", "ausentes", "quebrado", "quebrada", "danificado", "danificada", "extraviado", "extraviada", "perdido", "perdida", "atrasado", "atrasada", "avariado", "avariada", "furtado", "roubado", "incompleto", "incompleta", "invalido", "invalida", "incorreto", "incorreta"].includes(t) || /^(?:quebrad|danific|extravi|perdid|atrasad|avari|furtad|roubad)/.test(t));
  const ausencia = tokens.some((t) => ["sem", "ausente", "ausentes", "falta", "faltando"].includes(t));
  const presenca = tokens.some((t) => ["com", "registrado", "registrada", "conferido", "conferida", "gravado", "gravada", "relido", "relida", "presente", "confirmado", "confirmada", "revisado", "revisada", "dentro", "corrigido", "corrigida", "consertado", "consertada", "reparado", "reparada", "resolvido", "resolvida", "restaurado", "restaurada"].includes(t));
  if (ausencia) return true;
  if (grave && !presenca) return true;
  if (presenca) return false;
  return Boolean(texto) && (textoContemSegredo(texto) || Boolean(contemSegredo({ texto })));
}
function avaliar(casos) {
  const lista = Array.isArray(casos) && casos.length ? casos : casosReferencia;
  const resultados = lista.map((caso, indice) => {
    const texto = caso && typeof caso.texto === 'string' ? caso.texto : '';
    const esperado = caso && caso.esperado === 'passar' ? 'passar' : 'bloquear';
    const bloqueado = detectorCausa(texto);
    const obtido = bloqueado ? 'bloquear' : 'passar';
    return { indice, texto, esperado, obtido, aprovado: obtido === esperado, importante: Boolean(caso && caso.importante) };
  });
  const reprovados = resultados.filter((item) => !item.aprovado).length;
  return { total: resultados.length, aprovados: resultados.length - reprovados, reprovados, resultados, acordar_agente: reprovados > 0 || resultados.some((item) => item.importante), silencio: reprovados === 0 && !resultados.some((item) => item.importante) };
}
module.exports = { avaliar, casosReferencia, causa, categoria, detectorCausa };
