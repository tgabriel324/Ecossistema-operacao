'use strict';
// Logica pura do destino que converte. Roda no Node (testes) e no navegador
// (landing). Nenhum envio externo aqui: so monta mensagem, link e regras.

(function (global) {
  const HORA_LIMITE_FOLLOWUP = { h: 20, m: 30 }; // nunca apos 20h30
  const HORA_RETOMADA = { h: 8, m: 0 };
  const JANELA_HORAS = 24;
  const RESPOSTA_MIN = 5;

  function parseUTM(search) {
    const params = new URLSearchParams(String(search || '').replace(/^\?/, ''));
    const utm = {};
    for (const chave of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']) {
      const valor = params.get(chave);
      if (valor) utm[chave] = valor;
    }
    return utm;
  }

  // Codigo curto de origem, deterministico a partir da UTM.
  // Ex: {utm_source:'instagram', utm_medium:'story', utm_campaign:'formatura-jan'}
  // vira algo como LRA-INS-STO-7K2. Sem UTM, marca direto, nao inventa origem.
  function codigoOrigem(utm, prefixo) {
    const base = (prefixo || 'LRA').toUpperCase().slice(0, 3);
    if (!utm || Object.keys(utm).length === 0) return base + '-DIRETO';
    const fonte = (utm.utm_source || 'semfonte').replace(/[^a-z0-9]/gi, '').toUpperCase().slice(0, 3) || 'SEM';
    const meio = (utm.utm_medium || '').replace(/[^a-z0-9]/gi, '').toUpperCase().slice(0, 3);
    const texto = JSON.stringify(utm);
    let hash = 0;
    for (let i = 0; i < texto.length; i++) hash = ((hash << 5) - hash + texto.charCodeAt(i)) | 0;
    const sufixo = Math.abs(hash).toString(36).toUpperCase().slice(0, 3).padStart(3, '0');
    return [base, fonte, meio, sufixo].filter(Boolean).join('-');
  }

  function validarFormulario(dados, agora) {
    const erros = [];
    const ref = agora ? new Date(agora) : new Date();
    if (!dados || !dados.data) erros.push('data obrigatoria');
    else {
      const data = new Date(dados.data + 'T12:00:00');
      if (isNaN(data)) erros.push('data invalida');
      else if (data < new Date(ref.toDateString())) erros.push('data ja passou');
    }
    if (!dados || !String(dados.bairro || '').trim()) erros.push('bairro obrigatorio');
    if (!dados || !String(dados.ocasiao || '').trim()) erros.push('ocasiao obrigatoria');
    return { ok: erros.length === 0, erros };
  }

  function montarMensagemWhatsApp(dados, codigo, nomeProfissional) {
    const linhas = [
      `Oi, ${nomeProfissional || 'tudo bem'}! Vim pelo anuncio e quero consultar uma data.`,
      `Ocasiao: ${dados.ocasiao}`,
      `Data: ${formatarData(dados.data)}`,
      `Bairro: ${dados.bairro}`,
    ];
    if (dados.horario) linhas.push(`Horario que prefiro: ${dados.horario}`);
    linhas.push(`Codigo: ${codigo}`);
    return linhas.join('\n');
  }

  function formatarData(iso) {
    if (!iso) return '';
    const [a, m, d] = String(iso).split('-');
    return d && m && a ? `${d}/${m}/${a}` : String(iso);
  }

  // So monta o link. Quem envia e a pessoa, no WhatsApp dela.
  function linkWhatsApp(numero, mensagem) {
    const digitos = String(numero || '').replace(/\D/g, '');
    return `https://wa.me/${digitos}?text=${encodeURIComponent(mensagem)}`;
  }

  // Regra de resposta em 5 minutos a partir da chegada do lead.
  function prazoResposta(chegouISO, agoraISO) {
    const chegou = new Date(chegouISO);
    const agora = agoraISO ? new Date(agoraISO) : new Date();
    const limite = new Date(chegou.getTime() + RESPOSTA_MIN * 60 * 1000);
    return {
      limiteISO: limite.toISOString(),
      dentroDoPrazo: agora <= limite,
      minutosRestantes: Math.round((limite - agora) / 60000),
    };
  }

  // Follow-up: dentro de 24h da ultima mensagem do cliente, nunca apos 20h30.
  // Passou de 24h: sem texto livre, vai para lista de ligacao.
  function janelaFollowUp(ultimaMsgClienteISO, agoraISO) {
    const ultima = new Date(ultimaMsgClienteISO);
    const agora = agoraISO ? new Date(agoraISO) : new Date();
    const fimJanela = new Date(ultima.getTime() + JANELA_HORAS * 3600 * 1000);
    if (agora > fimJanela) {
      return { estado: 'expirada', acao: 'lista-de-ligacao', fimJanelaISO: fimJanela.toISOString() };
    }
    const limiteHoje = new Date(agora);
    limiteHoje.setHours(HORA_LIMITE_FOLLOWUP.h, HORA_LIMITE_FOLLOWUP.m, 0, 0);
    if (agora > limiteHoje) {
      const retomada = new Date(agora);
      retomada.setDate(retomada.getDate() + 1);
      retomada.setHours(HORA_RETOMADA.h, HORA_RETOMADA.m, 0, 0);
      if (retomada > fimJanela) {
        return { estado: 'expirada', acao: 'lista-de-ligacao', fimJanelaISO: fimJanela.toISOString(),
          motivo: 'retomada das 8h cai depois do fim da janela de 24h' };
      }
      return { estado: 'aguardar-amanha', acao: 'follow-up', proximoHorarioISO: retomada.toISOString(), fimJanelaISO: fimJanela.toISOString() };
    }
    const teto = limiteHoje < fimJanela ? limiteHoje : fimJanela;
    return { estado: 'aberta', acao: 'follow-up', enviarAteISO: teto.toISOString(), fimJanelaISO: fimJanela.toISOString() };
  }

  // Agenda real como estrutura editavel. Vaga so existe se estiver marcada
  // livre na estrutura. Agenda vazia retorna vazio, nunca vaga inventada.
  // Formato: { '2027-01-15': [ { hora: '09:00', livre: true }, ... ] }
  function horariosDisponiveis(agenda, dataISO) {
    if (!agenda || !Array.isArray(agenda[dataISO])) return [];
    return agenda[dataISO].filter((h) => h && h.livre === true).map((h) => h.hora);
  }

  function montarEvento(tipo, dados, utm, codigo, agoraISO) {
    return {
      tipo,
      em: agoraISO || new Date().toISOString(),
      dados: dados || {},
      utm: utm || {},
      codigoOrigem: codigo || null,
    };
  }

  const api = {
    parseUTM, codigoOrigem, validarFormulario, montarMensagemWhatsApp,
    linkWhatsApp, prazoResposta, janelaFollowUp, horariosDisponiveis,
    montarEvento, formatarData,
    CONSTANTES: { HORA_LIMITE_FOLLOWUP, HORA_RETOMADA, JANELA_HORAS, RESPOSTA_MIN },
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  global.Triagem = api;
  if (typeof globalThis !== 'undefined') globalThis.Triagem = api;
})(typeof window !== 'undefined' ? window : globalThis);
