'use strict';
// Configuracao editavel do destino. Trocar pelos dados reais aprovados.
// Nada aqui envia externo: o botao so abre o WhatsApp com mensagem pronta.

const CONFIG = {
  nomeProfissional: 'Lara',
  numeroWhatsApp: '5500000000000', // EXEMPLO, trocar pelo numero real aprovado
  regiao: 'Savassi e regiao, Belo Horizonte',
  faixaPrecoExemplo: 'R$ 000 a 000', // faixa editavel, nao e preco de fato
  prefixoCodigo: 'LRA',
  // Agenda real editavel. Vaga so aparece se marcada livre aqui.
  // Exemplo de preenchimento (apagar o comentario e ajustar):
  // agenda: { '2027-01-15': [ { hora: '09:00', livre: true }, { hora: '14:00', livre: false } ] },
  agenda: {},
};

const CHAVE_EVENTOS = 'destino-eventos-v1';

function lerEventos() {
  try { return JSON.parse(localStorage.getItem(CHAVE_EVENTOS)) || []; }
  catch { return []; }
}

function gravarEvento(evento) {
  const eventos = lerEventos();
  eventos.push(evento);
  localStorage.setItem(CHAVE_EVENTOS, JSON.stringify(eventos));
  return eventos;
}

function renderEventos() {
  const lista = document.getElementById('lista-eventos');
  const eventos = lerEventos(); // relido do localStorage, prova de gravacao
  lista.innerHTML = '';
  if (eventos.length === 0) {
    lista.innerHTML = '<li>Nenhum evento ainda.</li>';
    return;
  }
  for (const e of eventos.slice(-10).reverse()) {
    const li = document.createElement('li');
    li.textContent = `${e.em} , ${e.tipo} , codigo ${e.codigoOrigem || '-'}`;
    lista.appendChild(li);
  }
}

(function iniciar() {
  const utm = Triagem.parseUTM(window.location.search);
  const codigo = Triagem.codigoOrigem(utm, CONFIG.prefixoCodigo);

  document.getElementById('regiao').textContent = CONFIG.regiao;
  document.getElementById('faixa-preco').textContent = CONFIG.faixaPrecoExemplo;
  document.getElementById('codigo-origem').textContent = codigo;
  document.getElementById('utm-resumo').textContent = Object.keys(utm).length
    ? 'UTM: ' + Object.entries(utm).map(([k, v]) => `${k}=${v}`).join(' , ')
    : 'Sem UTM nesta visita, origem marcada como direto.';

  gravarEvento(Triagem.montarEvento('visita', {}, utm, codigo));
  renderEventos();

  const campoData = document.getElementById('campo-data');
  const campoHorario = document.getElementById('campo-horario');
  const notaAgenda = document.getElementById('agenda-nota');

  campoData.addEventListener('change', () => {
    const livres = Triagem.horariosDisponiveis(CONFIG.agenda, campoData.value);
    campoHorario.innerHTML = '<option value="">Consultar no WhatsApp</option>';
    for (const hora of livres) {
      const op = document.createElement('option');
      op.value = hora; op.textContent = hora;
      campoHorario.appendChild(op);
    }
    notaAgenda.textContent = livres.length
      ? `Horarios livres na agenda para ${Triagem.formatarData(campoData.value)}: ${livres.join(', ')}.`
      : 'Agenda sem horario publicado para esta data, consultar no WhatsApp. Nenhuma vaga e prometida aqui.';
  });

  document.getElementById('form-triagem').addEventListener('submit', (ev) => {
    ev.preventDefault();
    const dados = {
      ocasiao: document.getElementById('campo-ocasiao').value,
      data: campoData.value,
      bairro: document.getElementById('campo-bairro').value.trim(),
      horario: campoHorario.value,
    };
    const validacao = Triagem.validarFormulario(dados);
    const erroEl = document.getElementById('form-erro');
    if (!validacao.ok) {
      erroEl.textContent = 'Falta: ' + validacao.erros.join(', ') + '.';
      return;
    }
    erroEl.textContent = '';
    const mensagem = Triagem.montarMensagemWhatsApp(dados, codigo, CONFIG.nomeProfissional);
    const evento = Triagem.montarEvento('clique-whatsapp', { ...dados, mensagem }, utm, codigo);
    gravarEvento(evento);
    renderEventos();
    window.open(Triagem.linkWhatsApp(CONFIG.numeroWhatsApp, mensagem), '_blank');
  });

  document.getElementById('exportar').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(lerEventos(), null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'eventos-destino.json';
    a.click();
    URL.revokeObjectURL(a.href);
  });
})();
