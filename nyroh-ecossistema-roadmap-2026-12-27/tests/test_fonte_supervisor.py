import copy
import dataclasses
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nyroh_core import nucleo  # noqa: E402
from nyroh_core.fonte_supervisor import (  # noqa: E402
    Cerebros, FonteRegistry, FonteUnica, Supervisor, fonte_padrao,
    reiniciar_fonte_padrao,
)

_SESSAO_ADMIN = None


def sessao_admin():
    """Sessao owner real do nucleo para publicar fonte que governa."""
    global _SESSAO_ADMIN
    if _SESSAO_ADMIN is None:
        conn = nucleo.abrir_banco()
        tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
        nucleo.criar_usuario(
            conn, tenant, "owner@nyroh.com", "senha-owner-1", "owner")
        token = nucleo.autenticar(
            conn, tenant, "owner@nyroh.com", "senha-owner-1")
        _SESSAO_ADMIN = (conn, tenant, token)
    return _SESSAO_ADMIN


def publicar_padrao(fonte):
    conn, tenant, token = sessao_admin()
    return fonte_padrao().publicar(
        fonte, token_sessao=token, nucleo_conn=conn, tenant_id=tenant)


def reiniciar_padrao_teste(caminho=None):
    conn, tenant, token = sessao_admin()
    return reiniciar_fonte_padrao(
        caminho, token_sessao=token, nucleo_conn=conn,
        tenant_id=tenant)


T0 = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)  # domingo


class TestFonteUnica(unittest.TestCase):
    def setUp(self):
        # Registro padrao e unico e propaga: cada teste comeca da v1
        # e nenhum teste vaza versao publicada para o seguinte.
        reiniciar_padrao_teste()
        self.addCleanup(reiniciar_padrao_teste)

    def test_padrao_da_conversa(self):
        fonte = fonte_padrao().atual()
        self.assertEqual(fonte.oferta_centavos, 100_000)
        self.assertEqual(fonte.downsell_centavos, 38_000)
        self.assertEqual(fonte.suporte_dias_semana, (0, 1, 2, 3, 4, 5))
        self.assertEqual((fonte.suporte_inicio_hora, fonte.suporte_fim_hora), (8, 18))
        self.assertFalse(fonte.promessa_resultado)
        self.assertEqual(fonte.fidelidade_meses, 0)
        self.assertEqual(fonte.sla_minutos["lead_quente_para_closer"], 5)
        self.assertEqual(fonte.validar_interna(), [])

    def test_horario_suporte(self):
        fonte = fonte_padrao().atual()
        seg_10h = datetime(2026, 12, 28, 10, 0)   # segunda
        sab_17h = datetime(2027, 1, 2, 17, 0)     # sabado
        dom_10h = datetime(2026, 12, 27, 10, 0)   # domingo
        seg_18h = datetime(2026, 12, 28, 18, 0)
        self.assertTrue(fonte.dentro_horario_suporte(seg_10h))
        self.assertTrue(fonte.dentro_horario_suporte(sab_17h))
        self.assertFalse(fonte.dentro_horario_suporte(dom_10h))
        self.assertFalse(fonte.dentro_horario_suporte(seg_18h))

    def test_versao_cresce_e_hash_muda(self):
        reg = fonte_padrao()
        h1 = reg.atual().hash()
        with self.assertRaises(ValueError):
            publicar_padrao(FonteUnica(
                versao=1, vigente_desde="2026-12-27T00:00:00-03:00"))
        publicar_padrao(FonteUnica(
            versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=110_000))
        self.assertEqual(reg.atual().versao, 2)
        self.assertEqual(reg.obter(1).oferta_centavos, 100_000)
        self.assertNotEqual(reg.atual().hash(), h1)

    def test_interna_invalida_rejeitada(self):
        reg = FonteRegistry()
        with self.assertRaises(ValueError):
            reg.publicar(FonteUnica(versao=1, vigente_desde="2026-12-27T00:00:00-03:00",
                                    downsell_centavos=100_000))
        with self.assertRaises(ValueError):
            reg.publicar(FonteUnica(versao=1, vigente_desde="2026-12-27T00:00:00-03:00",
                                    promessa_resultado=True))
        with self.assertRaises(ValueError):
            reg.publicar(FonteUnica(versao=1, vigente_desde="2026-12-27T00:00:00-03:00",
                                    fidelidade_meses=12))

    def test_fonte_e_sla_imutaveis(self):
        sla_externo = {
            "primeira_resposta_suporte": 60,
            "lead_quente_para_closer": 5,
            "onboarding_inicio": 1440,
            "checkpoint_missao": 5,
        }
        fonte = FonteUnica(versao=1,
                           vigente_desde="2026-12-27T00:00:00-03:00",
                           sla_minutos=sla_externo)
        hash_antes = fonte.hash()
        sla_externo["lead_quente_para_closer"] = 999
        self.assertEqual(fonte.sla_minutos["lead_quente_para_closer"], 5)
        with self.assertRaises(TypeError):
            fonte.sla_minutos["lead_quente_para_closer"] = 999
        with self.assertRaises(TypeError):
            fonte.sla_suporte_minutos["critica"]["resolucao"] = 1
        with self.assertRaises(TypeError):
            fonte.sla_suporte_minutos["nova"] = {}
        with self.assertRaises(dataclasses.FrozenInstanceError):
            fonte.oferta_centavos = 1
        self.assertEqual(fonte.hash(), hash_antes)

    def test_sla_suporte_por_prioridade_e_resolucao(self):
        fonte = fonte_padrao().atual()
        self.assertEqual(fonte.sla_suporte("critica"),
                         {"primeira_resposta": 60, "resolucao": 480})
        self.assertEqual(fonte.sla_suporte("alta"),
                         {"primeira_resposta": 240, "resolucao": 1440})
        self.assertEqual(fonte.sla_suporte("normal"),
                         {"primeira_resposta": 480, "resolucao": 4320})
        self.assertEqual(fonte.sla_suporte("baixa"),
                         {"primeira_resposta": 1440, "resolucao": 7200})
        copia = fonte.sla_suporte("critica")
        copia["resolucao"] = 1
        self.assertEqual(fonte.sla_suporte("critica")["resolucao"], 480)
        with self.assertRaises(ValueError):
            fonte.sla_suporte("urgentissima")

    def test_sla_invalido_rejeitado_na_publicacao(self):
        reg = FonteRegistry()
        sla_lead_lento = {
            "primeira_resposta_suporte": 60,
            "lead_quente_para_closer": 15,
            "onboarding_inicio": 1440,
            "checkpoint_missao": 5,
        }
        with self.assertRaises(ValueError):
            reg.publicar(FonteUnica(
                versao=1, vigente_desde="2026-12-27T00:00:00-03:00",
                sla_minutos=sla_lead_lento))
        suporte_quebrado = {
            "critica": {"primeira_resposta": 60, "resolucao": 10},
            "alta": {"primeira_resposta": 30, "resolucao": 480},
            "normal": {"primeira_resposta": 480, "resolucao": 4320},
            "baixa": {"primeira_resposta": 240, "resolucao": 4320},
        }
        with self.assertRaises(ValueError):
            reg.publicar(FonteUnica(
                versao=1, vigente_desde="2026-12-27T00:00:00-03:00",
                sla_suporte_minutos=suporte_quebrado))

    def test_divergencia_bloqueante_e_desconhecido_bloqueante(self):
        reg = fonte_padrao()
        self.assertTrue(reg.conforme({"oferta_centavos": 100_000,
                                      "downsell_centavos": 38_000}))
        divs = reg.validar_divergencia({"oferta_centavos": 90_000,
                                        "campo_inventado": 1})
        por_campo = {d.campo: d for d in divs}
        self.assertEqual(por_campo["oferta_centavos"].severidade, "bloqueante")
        self.assertEqual(por_campo["oferta_centavos"].esperado, 100_000)
        # Desconhecido nao e aviso: peca com campo que a fonte nao
        # conhece nao esta conforme.
        self.assertEqual(
            por_campo["campo_inventado"].severidade, "bloqueante")
        self.assertFalse(reg.conforme({"campo_inventado": 1}))
        self.assertFalse(reg.conforme({"oferta_centavos": 90_000}))
        self.assertFalse(reg.conforme({"versao_fonte": 99}))

    def test_divergencia_compara_sla_e_fidelidade(self):
        reg = fonte_padrao()
        self.assertTrue(reg.conforme({
            "fidelidade_meses": 0,
            "sla_minutos": {"lead_quente_para_closer": 5},
            "sla_minutos.checkpoint_missao": 5,
            "sla_suporte_minutos": {
                "critica": {"primeira_resposta": 60, "resolucao": 480}},
            "sla_suporte_minutos.normal.resolucao": 4320,
        }))
        divs = reg.validar_divergencia({
            "fidelidade_meses": 12,
            "sla_minutos": {"lead_quente_para_closer": 15,
                            "sla_inventado": 1},
            "sla_suporte_minutos": {"alta": {"resolucao": 9999}},
        })
        por_campo = {d.campo: d for d in divs}
        self.assertEqual(por_campo["fidelidade_meses"].severidade,
                         "bloqueante")
        self.assertEqual(por_campo["fidelidade_meses"].esperado, 0)
        lead = por_campo["sla_minutos.lead_quente_para_closer"]
        self.assertEqual((lead.severidade, lead.esperado, lead.recebido),
                         ("bloqueante", 5, 15))
        self.assertEqual(
            por_campo["sla_minutos.sla_inventado"].severidade, "bloqueante")
        resolucao = por_campo["sla_suporte_minutos.alta.resolucao"]
        self.assertEqual((resolucao.severidade, resolucao.esperado),
                         ("bloqueante", 1440))
        self.assertFalse(reg.conforme({"fidelidade_meses": 12}))
        self.assertFalse(reg.conforme(
            {"sla_minutos": {"lead_quente_para_closer": 15}}))

    def test_divergencia_hash_versao_e_apelidos_bloqueantes(self):
        reg = fonte_padrao()
        fonte = reg.atual()
        self.assertTrue(reg.conforme({
            "hash": fonte.hash(), "versao": 1,
            "preco": 100_000, "oferta": 100_000,
            "preço": 100_000, "downsell": 38_000,
        }))
        for alegado in ({"hash": "0" * 64}, {"versao": 99},
                        {"hash_fonte": "errado"}, {"versao_fonte": 2},
                        {"preco": 90_000}, {"oferta": 90_000},
                        {"PRECO": 1}, {"mensalidade": 38000}):
            divs = reg.validar_divergencia(alegado)
            self.assertEqual(len(divs), 1, alegado)
            self.assertEqual(divs[0].severidade, "bloqueante", alegado)
            self.assertFalse(reg.conforme(alegado), alegado)

    def test_divergencia_float_e_bool_bloqueantes(self):
        reg = fonte_padrao()
        for alegado in ({"oferta_centavos": 100_000.0},
                        {"preco": 100_000.0},
                        {"versao": 1.0}, {"versao_fonte": True},
                        {"fidelidade_meses": False},
                        {"promessa_resultado": 0},
                        {"suporte_dias_semana": [0.0, 1, 2, 3, 4, 5]},
                        {"sla_minutos": {"lead_quente_para_closer": 5.0}},
                        {"sla_suporte_minutos":
                         {"critica": {"resolucao": 480.0}}}):
            divs = reg.validar_divergencia(alegado)
            self.assertTrue(divs, alegado)
            self.assertTrue(
                all(d.severidade == "bloqueante" for d in divs), alegado)
            self.assertFalse(reg.conforme(alegado), alegado)
        with self.assertRaises(ValueError):
            reg.validar_divergencia("oferta_centavos")


class TestSupervisor(unittest.TestCase):
    def setUp(self):
        self.sup = Supervisor()
        self.mid = self.sup.criar_missao(
            "camada1", "checklist 18 itens", "codigo com teste", "especialista-a",
            prazo=T0 + timedelta(hours=2), teto_voltas=2, quando=T0)

    def test_missao_exige_entrada_saida_dono(self):
        with self.assertRaises(ValueError):
            self.sup.criar_missao("x", "", "y", "dono", quando=T0)

    def test_checkpoint_exige_prova_e_atualiza_atividade(self):
        with self.assertRaises(ValueError):
            self.sup.registrar_checkpoint(self.mid, "etapa", "", quando=T0)
        self.sup.registrar_checkpoint(self.mid, "fonte", "teste verde",
                                      quando=T0 + timedelta(minutes=4))
        self.assertEqual(len(self.sup.checkpoints(self.mid)), 1)
        painel = self.sup.painel(quando=T0 + timedelta(minutes=5))
        self.assertEqual(painel["missoes"][0]["silencio_segundos"], 60)
        self.assertEqual(painel["contagem_por_estado"], {"em_execucao": 1})

    def test_checkpoint_so_do_dono_atual(self):
        with self.assertRaises(ValueError):
            self.sup.registrar_checkpoint(
                self.mid, "etapa", "prova", dono="especialista-b",
                quando=T0)
        self.sup.registrar_checkpoint(
            self.mid, "etapa", "prova", dono="especialista-a", quando=T0)
        hid = self.sup.propor_handoff(self.mid, "especialista-b", "fila",
                                      quando=T0)
        self.sup.confirmar_handoff(hid, "especialista-b", quando=T0)
        with self.assertRaises(ValueError):
            self.sup.registrar_checkpoint(
                self.mid, "etapa", "prova velha", dono="especialista-a",
                quando=T0)
        self.sup.registrar_checkpoint(
            self.mid, "etapa", "prova nova", dono="especialista-b",
            quando=T0)
        donos = [c["dono"] for c in self.sup.checkpoints(self.mid)]
        self.assertEqual(donos, ["especialista-a", "especialista-b"])

    def test_handoff_so_com_confirmacao_de_quem_recebe(self):
        hid = self.sup.propor_handoff(self.mid, "especialista-b", "fila",
                                      quando=T0)
        # sem confirmacao, dono continua quem passou
        self.assertEqual(self.sup.missao(self.mid)["dono"], "especialista-a")
        with self.assertRaises(ValueError):
            self.sup.confirmar_handoff(hid, "especialista-a", quando=T0)
        m = self.sup.confirmar_handoff(hid, "especialista-b", quando=T0)
        self.assertEqual(m["dono"], "especialista-b")
        self.assertEqual(m["estado"], "em_execucao")
        with self.assertRaises(ValueError):
            self.sup.confirmar_handoff(hid, "especialista-b", quando=T0)

    def test_handoff_recusado_mantem_dono(self):
        hid = self.sup.propor_handoff(self.mid, "especialista-b", "fila",
                                      quando=T0)
        m = self.sup.recusar_handoff(hid, "especialista-b", quando=T0)
        self.assertEqual(m["dono"], "especialista-a")

    def test_handoff_velho_superado_rejeitado(self):
        velho = self.sup.propor_handoff(self.mid, "especialista-b", "fila",
                                        quando=T0)
        novo = self.sup.propor_handoff(self.mid, "especialista-c", "fila",
                                       quando=T0 + timedelta(minutes=1))
        with self.assertRaises(ValueError):
            self.sup.confirmar_handoff(
                velho, "especialista-b", quando=T0 + timedelta(minutes=2))
        self.assertEqual(self.sup.missao(self.mid)["dono"], "especialista-a")
        m = self.sup.confirmar_handoff(
            novo, "especialista-c", quando=T0 + timedelta(minutes=2))
        self.assertEqual(m["dono"], "especialista-c")

    def test_handoff_expirado_por_tempo_rejeitado(self):
        hid = self.sup.propor_handoff(self.mid, "especialista-b", "fila",
                                      quando=T0)
        with self.assertRaises(ValueError):
            self.sup.confirmar_handoff(
                hid, "especialista-b", quando=T0 + timedelta(minutes=31))
        m = self.sup.missao(self.mid)
        self.assertEqual((m["dono"], m["estado"]),
                         ("especialista-a", "em_execucao"))
        # Repropor depois do vencimento volta a funcionar.
        hid2 = self.sup.propor_handoff(
            self.mid, "especialista-b", "fila de novo",
            quando=T0 + timedelta(minutes=32))
        m = self.sup.confirmar_handoff(
            hid2, "especialista-b", quando=T0 + timedelta(minutes=33))
        self.assertEqual(m["dono"], "especialista-b")

    def test_handoff_apos_conclusao_rejeitado(self):
        hid = self.sup.propor_handoff(self.mid, "especialista-b", "fila",
                                      quando=T0)
        self.sup.registrar_checkpoint(self.mid, "final", "prova final",
                                      quando=T0)
        self.sup.concluir(self.mid, "prova final", "auditora-maria", quando=T0)
        with self.assertRaises(ValueError):
            self.sup.confirmar_handoff(hid, "especialista-b", quando=T0)
        m = self.sup.missao(self.mid)
        self.assertEqual((m["dono"], m["estado"]),
                         ("especialista-a", "concluida"))

    def test_vigia_ok_acordar_substituir(self):
        ok = self.sup.vigia_decisoes(quando=T0 + timedelta(minutes=4))
        self.assertEqual(ok[0]["acao"], "ok")
        acordar = self.sup.vigia_decisoes(quando=T0 + timedelta(minutes=6))
        self.assertEqual(acordar[0]["acao"], "acordar")
        substituir = self.sup.vigia_decisoes(quando=T0 + timedelta(minutes=11))
        self.assertEqual(substituir[0]["acao"], "substituir_do_checkpoint")
        self.assertTrue(substituir[0]["requer_novo_dono_confirmado"])

    def test_vigia_sem_novo_dono_confirmado_nao_orfana(self):
        self.sup.registrar_checkpoint(self.mid, "metade", "arquivo salvo",
                                      quando=T0)
        decisoes = self.sup.aplicar_vigia(quando=T0 + timedelta(minutes=11))
        self.assertEqual(decisoes[0]["acao"], "substituir_do_checkpoint")
        self.assertFalse(decisoes[0]["aplicado"])
        self.assertIsNone(decisoes[0]["novo_dono"])
        self.assertEqual(decisoes[0]["ultimo_checkpoint"]["etapa"], "metade")
        m = self.sup.missao(self.mid)
        self.assertEqual((m["dono"], m["estado"]),
                         ("especialista-a", "em_execucao"))
        # Confirmacao falsa tambem nao transfere nem orfana.
        decisoes = self.sup.aplicar_vigia(
            quando=T0 + timedelta(minutes=12),
            substitutos_confirmados={
                self.mid: {"novo_dono": "especialista-b",
                           "confirmado": False}})
        self.assertFalse(decisoes[0]["aplicado"])
        self.assertEqual(self.sup.missao(self.mid)["dono"], "especialista-a")

    def test_vigia_com_novo_dono_confirmado_transfere_do_checkpoint(self):
        self.sup.registrar_checkpoint(self.mid, "metade", "arquivo salvo",
                                      quando=T0)
        self.sup.registrar_confirmacao_receptor(
            self.mid, "especialista-b", quando=T0 + timedelta(minutes=10))
        decisoes = self.sup.aplicar_vigia(
            quando=T0 + timedelta(minutes=11),
            substitutos_confirmados={self.mid: "especialista-b"})
        self.assertTrue(decisoes[0]["aplicado"])
        self.assertEqual(decisoes[0]["novo_dono"], "especialista-b")
        m = self.sup.missao(self.mid)
        self.assertEqual((m["dono"], m["estado"]),
                         ("especialista-b", "em_execucao"))
        # Checkpoint anterior continua la para retomar sem recomecar.
        self.assertEqual(len(self.sup.checkpoints(self.mid)), 1)
        self.assertEqual(
            self.sup.vigia_decisoes(quando=T0 + timedelta(minutes=12))[0]
            ["acao"], "ok")

    def test_teto_voltas_e_prazo_escalam(self):
        for _ in range(3):
            self.sup.registrar_volta(self.mid)
        d = self.sup.vigia_decisoes(quando=T0 + timedelta(minutes=1))
        self.assertEqual(d[0]["acao"], "escalar_supervisor")
        sup2 = Supervisor()
        mid2 = sup2.criar_missao("t", "e", "s", "dono", prazo=T0, quando=T0)
        d2 = sup2.vigia_decisoes(quando=T0 + timedelta(minutes=1))
        self.assertEqual(d2[0]["acao"], "escalar_supervisor")
        self.assertEqual(d2[0]["missao_id"], mid2)

    def test_conclusao_exige_checkpoint_prova_e_auditor_diferente(self):
        # Sem checkpoint, prova solta e auditor nao concluem.
        with self.assertRaises(ValueError):
            self.sup.concluir(self.mid, "prova solta", "auditora-maria", quando=T0)
        self.sup.registrar_checkpoint(self.mid, "final",
                                      "teste verde no lugar real", quando=T0)
        with self.assertRaises(ValueError):
            self.sup.concluir(self.mid, "", "auditora-maria", quando=T0)
        with self.assertRaises(ValueError):
            self.sup.concluir(self.mid, "teste verde no lugar real",
                              "especialista-a", quando=T0)
        # Prova diferente da prova do ultimo checkpoint nao conclui.
        with self.assertRaises(ValueError):
            self.sup.concluir(self.mid, "outra prova inventada", "auditor",
                              quando=T0)
        m = self.sup.concluir(self.mid, "teste verde no lugar real",
                              "auditora-maria", quando=T0)
        self.assertEqual(m["estado"], "concluida")
        self.assertEqual(self.sup.vigia_decisoes(quando=T0), [])

    def test_vigia_alegacao_sem_registro_nao_transfere(self):
        self.sup.registrar_checkpoint(self.mid, "metade", "arquivo salvo",
                                      quando=T0)
        alegacoes = (
            {self.mid: "especialista-b"},
            {self.mid: ("especialista-b", True)},
            {self.mid: {"novo_dono": "especialista-b",
                        "confirmado": True}},
            "especialista-b",
        )
        for alegacao in alegacoes:
            decisoes = self.sup.aplicar_vigia(
                quando=T0 + timedelta(minutes=11),
                substitutos_confirmados=alegacao)
            self.assertFalse(decisoes[0]["aplicado"], alegacao)
            self.assertFalse(
                decisoes[0]["confirmacao_receptor_registrada"], alegacao)
            self.assertEqual(self.sup.missao(self.mid)["dono"],
                             "especialista-a", alegacao)

    def test_vigia_confirmacao_registrada_expirada_ou_divergente(self):
        self.sup.registrar_checkpoint(self.mid, "metade", "arquivo salvo",
                                      quando=T0)
        # Registro expirado nao transfere.
        self.sup.registrar_confirmacao_receptor(
            self.mid, "especialista-b", quando=T0, validade_minutos=5)
        decisoes = self.sup.aplicar_vigia(quando=T0 + timedelta(minutes=11))
        self.assertFalse(decisoes[0]["aplicado"])
        # Indicado divergente do receptor registrado nao transfere.
        self.sup.registrar_confirmacao_receptor(
            self.mid, "especialista-b", quando=T0 + timedelta(minutes=11))
        decisoes = self.sup.aplicar_vigia(
            quando=T0 + timedelta(minutes=12),
            substitutos_confirmados={self.mid: "especialista-c"})
        self.assertFalse(decisoes[0]["aplicado"])
        self.assertEqual(decisoes[0]["receptor_confirmado"],
                         "especialista-b")
        self.assertEqual(self.sup.missao(self.mid)["dono"], "especialista-a")
        # Sem indicacao divergente, o registro do receptor transfere
        # e a confirmacao usada nao transfere de novo.
        decisoes = self.sup.aplicar_vigia(quando=T0 + timedelta(minutes=13))
        self.assertTrue(decisoes[0]["aplicado"])
        self.assertEqual(self.sup.missao(self.mid)["dono"], "especialista-b")
        decisoes = self.sup.aplicar_vigia(quando=T0 + timedelta(minutes=24))
        self.assertEqual(decisoes[0]["acao"], "substituir_do_checkpoint")
        self.assertFalse(decisoes[0]["aplicado"])
        self.assertEqual(self.sup.missao(self.mid)["dono"], "especialista-b")
        # Receptor generico ou igual ao dono nao registra.
        with self.assertRaises(ValueError):
            self.sup.registrar_confirmacao_receptor(
                self.mid, "agente", quando=T0)
        with self.assertRaises(ValueError):
            self.sup.registrar_confirmacao_receptor(
                self.mid, "especialista-b", quando=T0)

    def test_auditor_identidade_nomeada_diferente(self):
        self.sup.registrar_checkpoint(self.mid, "final", "prova final",
                                      quando=T0)
        for auditor in ("auditor", "sistema", "anonimo", "", "  ",
                        123, True, None, "especialista-a",
                        " Especialista-A "):
            with self.assertRaises(ValueError, msg=repr(auditor)):
                self.sup.concluir(self.mid, "prova final", auditor,
                                  quando=T0)
        m = self.sup.concluir(self.mid, "prova final", "Maria Silva",
                              quando=T0)
        self.assertEqual(m["auditor"], "Maria Silva")


class TestCerebros(unittest.TestCase):
    def setUp(self):
        reiniciar_padrao_teste()
        self.addCleanup(reiniciar_padrao_teste)
        self.c = Cerebros()
        self.c.semear_da_fonte(fonte_padrao().atual())

    def test_precedencia_cliente_nicho_mae(self):
        self.c.definir("mae", "tom", "direto", 1, "mae v1")
        self.c.definir("nicho", "tom", "tecnico de pelicula", 1,
                       "nicho pelicula", nicho_id="pelicula")
        r = self.c.resolver("tom", nicho_id="pelicula")
        self.assertEqual((r["valor"], r["camada"]), ("tecnico de pelicula", "nicho"))
        self.assertEqual(r["conflitos"][0]["tipo"], "sobrescrita_por_precedencia")
        self.c.definir("cliente", "tom", "nome do cliente primeiro", 1,
                       "onboarding", nicho_id="pelicula",
                       cliente_id="cliente-1")
        r = self.c.resolver("tom", nicho_id="pelicula",
                            cliente_id="cliente-1")
        self.assertEqual(r["camada"], "cliente")

    def test_chave_protegida_mae_vence_e_registra_bloqueante(self):
        self.c.definir("cliente", "oferta_centavos", 50_000, 1,
                       "tentativa cliente", cliente_id="cliente-1")
        r = self.c.resolver("oferta_centavos", cliente_id="cliente-1")
        self.assertEqual(r["valor"], 100_000)
        self.assertEqual(r["camada"], "mae")
        self.assertEqual(r["conflitos"][0]["tipo"], "bloqueante")

    def test_chave_protegida_sem_mae_semeada_nao_vale(self):
        c = Cerebros()  # sem semear a mae
        c.definir("cliente", "oferta_centavos", 50_000, 1, "tentativa",
                  cliente_id="cliente-1")
        c.definir("nicho", "fidelidade_meses", 12, 1, "tentativa",
                  nicho_id="pelicula")
        r = c.resolver("oferta_centavos", cliente_id="cliente-1")
        self.assertFalse(r["encontrado"])
        self.assertIsNone(r["valor"])
        self.assertEqual(r["conflitos"][0]["tipo"], "bloqueante")
        r = c.resolver("fidelidade_meses", nicho_id="pelicula")
        self.assertFalse(r["encontrado"])
        self.assertIsNone(r["valor"])
        # Depois que a mae e semeada, vale a fonte, nunca a tentativa.
        c.semear_da_fonte(fonte_padrao().atual())
        r = c.resolver("oferta_centavos", cliente_id="cliente-1")
        self.assertEqual((r["valor"], r["camada"]), (100_000, "mae"))

    def test_mae_semeada_nao_sobrescreve_fora_da_fonte(self):
        with self.assertRaises(ValueError):
            self.c.definir("mae", "oferta_centavos", 50_000, 99, "manual")
        reg = fonte_padrao()
        publicar_padrao(FonteUnica(
            versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=110_000))
        self.c.semear_da_fonte(reg.atual())
        self.assertEqual(self.c.resolver("oferta_centavos")["valor"], 110_000)

    def test_isolamento_por_nicho_id_e_cliente_id(self):
        self.c.definir("mae", "tom", "direto", 1, "mae v1")
        self.c.definir("nicho", "tom", "tecnico de pelicula", 1, "nicho",
                       nicho_id="pelicula")
        self.c.definir("nicho", "tom", "tecnico de refrigeracao", 1,
                       "nicho", nicho_id="refrigeracao")
        self.c.definir("cliente", "tom", "tom do cliente um", 1,
                       "onboarding", nicho_id="pelicula",
                       cliente_id="cliente-1")
        self.c.definir("cliente", "tom", "tom do cliente dois", 1,
                       "onboarding", nicho_id="refrigeracao",
                       cliente_id="cliente-2")
        self.assertEqual(
            self.c.resolver("tom", nicho_id="pelicula",
                            cliente_id="cliente-1")["valor"],
            "tom do cliente um")
        self.assertEqual(
            self.c.resolver("tom", nicho_id="refrigeracao",
                            cliente_id="cliente-2")["valor"],
            "tom do cliente dois")
        # Sem ids, so a mae aparece. Nicho e cliente nao vazam.
        r = self.c.resolver("tom")
        self.assertEqual((r["valor"], r["camada"]), ("direto", "mae"))
        # Cliente de pelicula resolvido no nicho errado nao vaza.
        r = self.c.resolver("tom", nicho_id="refrigeracao",
                            cliente_id="cliente-1")
        self.assertEqual(r["valor"], "tecnico de refrigeracao")
        self.assertTrue(any(c["tipo"] == "isolamento"
                            for c in r["conflitos"]))
        self.assertNotIn("valor_tentado",
                         [c for c in r["conflitos"]
                          if c["tipo"] == "isolamento"][0])

    def test_escrita_sem_id_de_isolamento_rejeitada(self):
        with self.assertRaises(ValueError):
            self.c.definir("nicho", "tom", "x", 1, "fonte")
        with self.assertRaises(ValueError):
            self.c.definir("cliente", "tom", "x", 1, "fonte")
        with self.assertRaises(ValueError):
            self.c.definir("mae", "tom", "x", 1, "fonte",
                           cliente_id="cliente-1")

    def test_valor_mutavel_e_copiado_na_escrita_e_na_leitura(self):
        regioes = ["BH"]
        self.c.definir("cliente", "regioes", regioes, 1, "onboarding",
                       cliente_id="cliente-1")
        regioes.append("SP")
        r = self.c.resolver("regioes", cliente_id="cliente-1")
        self.assertEqual(r["valor"], ["BH"])
        r["valor"].append("RJ")
        self.assertEqual(
            self.c.resolver("regioes", cliente_id="cliente-1")["valor"],
            ["BH"])

    def test_versionamento_e_conflito_duro(self):
        self.c.definir("nicho", "regioes", ["BH"], 1, "pesquisa",
                       nicho_id="pelicula")
        with self.assertRaises(ValueError):
            self.c.definir("nicho", "regioes", ["SP"], 1, "outra fonte",
                           nicho_id="pelicula")
        with self.assertRaises(ValueError):
            self.c.definir("nicho", "regioes", ["SP"], 0, "velha",
                           nicho_id="pelicula")
        # Outro nicho, mesma versao e valor diferente, nao conflita.
        self.c.definir("nicho", "regioes", ["Goiania"], 1, "pesquisa",
                       nicho_id="refrigeracao")
        self.c.definir("nicho", "regioes", ["BH", "Contagem"], 2,
                       "pesquisa nova", nicho_id="pelicula")
        self.assertEqual(
            self.c.resolver("regioes", nicho_id="pelicula")["valor"],
            ["BH", "Contagem"])
        self.assertEqual(
            len(self.c.historico("regioes", nicho_id="pelicula")), 2)

    def test_chave_ausente_e_camada_invalida(self):
        self.assertFalse(self.c.resolver("nada")["encontrado"])
        with self.assertRaises(ValueError):
            self.c.definir("filho", "x", 1, 1, "fonte")

    def test_mae_protegida_so_fonte_sempre(self):
        # Antes da semeadura, manual na mae ja e rejeitado.
        c = Cerebros()
        with self.assertRaises(ValueError):
            c.definir("mae", "oferta_centavos", 50_000, 1, "manual")
        with self.assertRaises(ValueError):
            c.definir("mae", "preco", 100_000, 1, "manual igual")
        self.assertFalse(c.resolver("oferta_centavos")["encontrado"])
        # Depois da semeadura, mesmo valor igual nao entra manual.
        with self.assertRaises(ValueError):
            self.c.definir("mae", "oferta_centavos", 100_000, 2, "manual")
        with self.assertRaises(ValueError):
            self.c.definir("mae", "oferta", 100_000, 2, "manual")
        # Hash e versao da mae tambem so vem da fonte semeada.
        with self.assertRaises(ValueError):
            self.c.definir("mae", "hash", "0" * 64, 2, "manual")
        self.assertEqual(self.c.resolver("hash")["valor"],
                         fonte_padrao().atual().hash())
        self.assertEqual(self.c.resolver("versao")["valor"], 1)
        # Chave nao protegida da mae continua manual.
        self.c.definir("mae", "tom", "direto", 1, "mae v1")
        self.assertEqual(self.c.resolver("tom")["valor"], "direto")

    def test_apelidos_preco_oferta_protegidos(self):
        for apelido in ("preco", "preço", "PRECO", "oferta",
                        "preco_oferta", "mensalidade"):
            c = Cerebros()
            c.semear_da_fonte(fonte_padrao().atual())
            c.definir("cliente", apelido, 50_000, 1, "tentativa",
                      cliente_id="cliente-1")
            r = c.resolver(apelido, cliente_id="cliente-1")
            self.assertEqual(r["chave"], "oferta_centavos", apelido)
            self.assertEqual((r["valor"], r["camada"]),
                             (100_000, "mae"), apelido)
            self.assertEqual(r["conflitos"][0]["tipo"], "bloqueante",
                             apelido)
            r = c.resolver("oferta_centavos", cliente_id="cliente-1")
            self.assertEqual(r["valor"], 100_000, apelido)
        # Sem mae semeada, apelido tambem nao vira valor vigente.
        c = Cerebros()
        c.definir("cliente", "preco", 50_000, 1, "tentativa",
                  cliente_id="cliente-1")
        r = c.resolver("oferta", cliente_id="cliente-1")
        self.assertFalse(r["encontrado"])
        self.assertIsNone(r["valor"])


class TestVolta3FonteCerebros(unittest.TestCase):
    """Probes da auditoria final, camada 1."""

    def setUp(self):
        reiniciar_padrao_teste()
        self.addCleanup(reiniciar_padrao_teste)

    def test_registro_unico_padrao_propaga_para_modulos(self):
        self.assertIs(fonte_padrao(), fonte_padrao())
        # Reinicio troca o conteudo, nao o objeto: quem segurou a
        # referencia do padrao continua no registro que manda.
        referencia = fonte_padrao()
        self.assertIs(reiniciar_fonte_padrao(), referencia)
        self.assertEqual(referencia.atual().versao, 1)
        cerebros = Cerebros()
        cerebros.semear_da_fonte(fonte_padrao().atual())
        self.assertEqual(
            cerebros.resolver("oferta_centavos")["valor"], 100_000)
        publicar_padrao(FonteUnica(
            versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=120_000, downsell_centavos=40_000))
        # Mesmo registro em toda leitura nova, sem retrato velho.
        self.assertEqual(fonte_padrao().atual().versao, 2)
        self.assertEqual(fonte_padrao().obter(1).oferta_centavos, 100_000)
        # Cerebros semeado do padrao acompanha sem ressemeadura manual.
        r = cerebros.resolver("oferta_centavos")
        self.assertEqual((r["valor"], r["versao"]), (120_000, 2))
        # Dinheiro le a fonte viva do padrao e enxerga o preco novo.
        from nyroh_core.dinheiro import precos_permitidos
        self.assertEqual(precos_permitidos(),
                         frozenset({120_000, 40_000}))

    def test_registro_persistido_em_arquivo_rele(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "fonte.db"
            reg = FonteRegistry(
                FonteUnica(versao=1,
                           vigente_desde="2026-12-27T00:00:00-03:00"),
                caminho=caminho)
            conn, tenant, token = sessao_admin()
            reg.publicar(FonteUnica(
                versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
                oferta_centavos=120_000, downsell_centavos=40_000),
                token_sessao=token, nucleo_conn=conn, tenant_id=tenant)
            hash_v2 = reg.atual().hash()
            reg.fechar()
            relido = FonteRegistry(caminho=caminho)
            self.assertEqual(relido.versoes(), (1, 2))
            self.assertEqual(relido.atual().hash(), hash_v2)
            self.assertEqual(relido.obter(1).oferta_centavos, 100_000)
            relido.fechar()
            # Padrao persistido no arquivo: publicar grava e o
            # reinicio do padrao rele do arquivo, nao da memoria.
            padrao = reiniciar_padrao_teste(caminho)
            self.assertEqual(padrao.atual().versao, 2)
            publicar_padrao(FonteUnica(
                versao=3, vigente_desde="2026-12-27T00:00:00-03:00",
                oferta_centavos=130_000, downsell_centavos=45_000))
            self.assertEqual(
                reiniciar_padrao_teste(caminho).atual().versao, 3)

    def test_apelidos_valor_ticket_investimento_horario_protegidos(self):
        reg = fonte_padrao()
        for apelido in ("valor", "ticket", "investimento",
                        "preco_mensal", "preco_assinatura",
                        "valor_da_assinatura", "custo_mensal"):
            divs = reg.validar_divergencia({apelido: 50_000})
            self.assertEqual(len(divs), 1, apelido)
            self.assertEqual(divs[0].severidade, "bloqueante", apelido)
            self.assertEqual(divs[0].esperado, 100_000, apelido)
            self.assertTrue(reg.conforme({apelido: 100_000}), apelido)
            cerebros = Cerebros()
            cerebros.semear_da_fonte(reg.atual())
            cerebros.definir("cliente", apelido, 50_000, 1, "tentativa",
                             cliente_id="cliente-1")
            r = cerebros.resolver(apelido, cliente_id="cliente-1")
            self.assertEqual(r["chave"], "oferta_centavos", apelido)
            self.assertTrue(r["protegida"], apelido)
            self.assertEqual((r["valor"], r["camada"]),
                             (100_000, "mae"), apelido)
            self.assertEqual(r["conflitos"][0]["tipo"], "bloqueante",
                             apelido)
        # Horario e o par de suporte protegido.
        for alegado in ("24h", [0, 24], {"inicio": 0, "fim": 24}, 8):
            divs = reg.validar_divergencia({"horario": alegado})
            self.assertEqual(divs[0].severidade, "bloqueante",
                             repr(alegado))
            self.assertEqual(divs[0].esperado, [8, 18], repr(alegado))
        for alegado in ([8, 18], "8h as 18h", "08:00-18:00",
                        {"inicio": 8, "fim": 18}):
            self.assertTrue(reg.conforme({"horario": alegado}),
                            repr(alegado))
        cerebros = Cerebros()
        cerebros.semear_da_fonte(reg.atual())
        cerebros.definir("nicho", "horario", "24h", 1, "tentativa",
                         nicho_id="pelicula")
        r = cerebros.resolver("horario", nicho_id="pelicula")
        self.assertEqual(r["chave"], "suporte_horario")
        self.assertTrue(r["protegida"])
        self.assertEqual((r["valor"], r["camada"]), ([8, 18], "mae"))
        self.assertEqual(r["conflitos"][0]["tipo"], "bloqueante")
        # Sem mae semeada, apelido novo tambem nao vira vigente.
        sem_mae = Cerebros()
        sem_mae.definir("cliente", "ticket", 50_000, 1, "tentativa",
                        cliente_id="cliente-1")
        r = sem_mae.resolver("investimento", cliente_id="cliente-1")
        self.assertFalse(r["encontrado"])
        self.assertIsNone(r["valor"])

    def test_historico_escopo_obrigatorio_sem_vazamento(self):
        c = Cerebros()
        c.semear_da_fonte(fonte_padrao().atual())
        c.definir("mae", "tom", "direto", 1, "mae v1")
        c.definir("nicho", "tom", "tecnico pelicula", 1, "nicho",
                  nicho_id="pelicula")
        c.definir("nicho", "tom", "tecnico refrigeracao", 1, "nicho",
                  nicho_id="refrigeracao")
        c.definir("cliente", "tom", "tom cliente um", 1, "onboarding",
                  nicho_id="pelicula", cliente_id="cliente-1")
        c.definir("cliente", "tom", "tom cliente dois", 1, "onboarding",
                  nicho_id="refrigeracao", cliente_id="cliente-2")
        # Sem escopo nao ha historico, nem com chave, nem aberto.
        with self.assertRaises(ValueError):
            c.historico()
        with self.assertRaises(ValueError):
            c.historico("tom")
        with self.assertRaises(ValueError):
            c.historico("tom", camada="nicho")
        with self.assertRaises(ValueError):
            c.historico("tom", camada="cliente")
        valores = lambda entradas: [e["valor"] for e in entradas]
        self.assertEqual(valores(c.historico("tom", camada="mae")),
                         ["direto"])
        do_nicho = valores(c.historico("tom", nicho_id="pelicula"))
        self.assertEqual(do_nicho, ["direto", "tecnico pelicula"])
        do_cliente = valores(c.historico("tom", cliente_id="cliente-1"))
        self.assertEqual(do_cliente, ["direto", "tom cliente um"])
        completo = valores(c.historico(
            "tom", nicho_id="pelicula", cliente_id="cliente-1"))
        self.assertEqual(
            completo,
            ["direto", "tecnico pelicula", "tom cliente um"])
        for entradas in (do_nicho, do_cliente, completo):
            self.assertNotIn("tecnico refrigeracao", entradas)
            self.assertNotIn("tom cliente dois", entradas)

    def test_semear_so_fonte_registrada_e_atual(self):
        c = Cerebros()
        fabricada = FonteUnica(
            versao=99, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=200_000, downsell_centavos=10_000)
        with self.assertRaises(ValueError):
            c.semear_da_fonte(fabricada)
        self.assertFalse(c.resolver("oferta_centavos")["encontrado"])
        # Mesma versao do padrao com outro conteudo tambem nao semeia.
        adulterada = FonteUnica(
            versao=1, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=200_000, downsell_centavos=10_000)
        with self.assertRaises(ValueError):
            c.semear_da_fonte(adulterada)
        # Registro proprio: fonte dele so semeia com o registro nomeado.
        registro = FonteRegistry(FonteUnica(
            versao=1, vigente_desde="2026-12-27T00:00:00-03:00"))
        conn, tenant, token = sessao_admin()
        registro.publicar(FonteUnica(
            versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=120_000, downsell_centavos=40_000),
            token_sessao=token, nucleo_conn=conn, tenant_id=tenant)
        with self.assertRaises(ValueError):
            c.semear_da_fonte(registro.atual())
        c.semear_da_fonte(registro)
        self.assertEqual(c.resolver("oferta_centavos")["valor"], 120_000)
        outro = Cerebros()
        outro.semear_da_fonte(registro.atual(), registro=registro)
        self.assertEqual(
            outro.resolver("oferta_centavos")["valor"], 120_000)
        # Versao antiga registrada nao semeia por cima da atual.
        registro.publicar(FonteUnica(
            versao=3, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=130_000, downsell_centavos=45_000),
            token_sessao=token)
        with self.assertRaises(ValueError):
            Cerebros().semear_da_fonte(
                registro.obter(2), registro=registro)
        # E quem ja semeou do registro acompanha a versao nova.
        self.assertEqual(c.resolver("oferta_centavos")["valor"], 130_000)

    def test_serializacao_fonte_e_cerebros_com_hash(self):
        reg = fonte_padrao()
        publicar_padrao(FonteUnica(
            versao=2, vigente_desde="2026-12-27T00:00:00-03:00",
            oferta_centavos=120_000, downsell_centavos=40_000))
        dados = reg.to_dict()
        relido = FonteRegistry.from_dict(copy.deepcopy(dados))
        self.assertEqual(relido.versoes(), (1, 2))
        # Volta 8: cadeia serializada com assinatura do owner
        # confere na carga e carrega selada governando.
        self.assertTrue(relido.selado)
        self.assertEqual(relido.atual().oferta_centavos, 120_000)
        # Sem a assinatura, a mesma v2 e forjada: nao sela nem governa.
        forjada = copy.deepcopy(dados)
        forjada["assinaturas"] = {}
        relida_forjada = FonteRegistry.from_dict(forjada)
        self.assertFalse(relida_forjada.selado)
        with self.assertRaises(PermissionError):
            relida_forjada.atual()
        self.assertEqual(
            FonteUnica.from_dict(reg.atual().to_dict()).hash(),
            reg.atual().hash())
        adulterado = copy.deepcopy(dados)
        adulterado["versoes"][1]["oferta_centavos"] = 1
        with self.assertRaises(ValueError):
            FonteRegistry.from_dict(adulterado)
        desconhecido = copy.deepcopy(dados)
        desconhecido["versoes"][1]["campo_novo"] = 1
        with self.assertRaises(ValueError):
            FonteRegistry.from_dict(desconhecido)

        c = Cerebros()
        c.semear_da_fonte(reg)
        c.definir("mae", "tom", "direto", 1, "mae v1")
        c.definir("cliente", "tom", "tom cliente um", 1, "onboarding",
                  nicho_id="pelicula", cliente_id="cliente-1")
        c.definir("cliente", "ticket", 50_000, 1, "tentativa",
                  cliente_id="cliente-1")
        serializado = c.to_dict()
        volta = Cerebros.from_dict(
            copy.deepcopy(serializado), registro_fonte=reg)
        self.assertEqual(
            volta.resolver("tom", cliente_id="cliente-1")["valor"],
            "tom cliente um")
        r = volta.resolver("ticket", cliente_id="cliente-1")
        self.assertEqual((r["valor"], r["camada"]), (120_000, "mae"))
        # Mae protegida adulterada na serializacao recusa a carga.
        adulterado = copy.deepcopy(serializado)
        for entrada in adulterado["entradas"]:
            if entrada["chave"] == "oferta_centavos" \
                    and entrada["camada"] == "mae":
                entrada["valor"] = 1
        with self.assertRaises(ValueError):
            Cerebros.from_dict(adulterado, registro_fonte=reg)


class TestFonteValidacaoEstrita(unittest.TestCase):
    """Fonte invalida reprova nomeada, nada e completado em silencio."""

    VIGENTE = "2026-12-27T00:00:00-03:00"

    def fonte(self, **kw):
        kw.setdefault("versao", 1)
        kw.setdefault("vigente_desde", self.VIGENTE)
        return FonteUnica(**kw)

    def test_validar_interna_nomeia_cada_campo_invalido(self):
        casos = [
            (dict(versao=0), "versao deve ser inteiro"),
            (dict(oferta_centavos=0), "oferta deve ser positiva"),
            (dict(downsell_centavos=100_000), "downsell deve ser positivo"),
            (dict(suporte_dias_semana=(0, 0)), "dias de suporte invalidos"),
            (dict(suporte_dias_semana=(7,)), "dias de suporte invalidos"),
            (dict(suporte_inicio_hora=18, suporte_fim_hora=8),
             "horario de suporte invalido"),
            (dict(promessa_resultado=True), "promessa de resultado proibida"),
            (dict(fidelidade_meses=12), "fidelidade proibida"),
            (dict(vigente_desde="2026-12-27"), "exige fuso horario"),
            (dict(vigente_desde="nao-e-data"), "nao e ISO 8601"),
        ]
        for kw, trecho in casos:
            versao = kw.pop("versao", 1)
            vigente = kw.pop("vigente_desde", self.VIGENTE)
            erros = FonteUnica(versao=versao, vigente_desde=vigente,
                               **kw).validar_interna()
            self.assertTrue(any(trecho in e for e in erros), (kw, erros))
        self.assertEqual(self.fonte().validar_interna(), [])

    def test_validar_sla_catalogo_fechado_e_tetos(self):
        sla = {"primeira_resposta_suporte": 60,
               "lead_quente_para_closer": 5, "onboarding_inicio": 1440,
               "checkpoint_missao": 5}
        for mutacao, trecho in [
                ({"checkpoint_missao": 6}, "checkpoint acima do teto"),
                ({"lead_quente_para_closer": 6}, "lead quente acima do teto"),
                ({"onboarding_inicio": 0}, "sla invalido"),
                ({"inventado": 1}, "fora do catalogo fechado")]:
            erros = self.fonte(sla_minutos={**sla, **mutacao}).validar_interna()
            self.assertTrue(any(trecho in e for e in erros), (mutacao, erros))
        faltante = {k: v for k, v in sla.items() if k != "onboarding_inicio"}
        erros = self.fonte(sla_minutos=faltante).validar_interna()
        self.assertTrue(any("sla obrigatorio ausente" in e for e in erros))
        erros = self.fonte(sla_minutos="nao-e-mapa").validar_interna()
        self.assertIn("sla_minutos deve ser um mapa", erros)

    def test_validar_sla_suporte_catalogo_e_ordem(self):
        base = {"critica": {"primeira_resposta": 60, "resolucao": 480},
                "alta": {"primeira_resposta": 240, "resolucao": 1440},
                "normal": {"primeira_resposta": 480, "resolucao": 4320},
                "baixa": {"primeira_resposta": 1440, "resolucao": 7200}}
        def erros_com(mutacao):
            copia = copy.deepcopy(base)
            mutacao(copia)
            return self.fonte(sla_suporte_minutos=copia).validar_interna()
        casos = [
            (lambda c: c.update(urgente={"primeira_resposta": 1,
                                         "resolucao": 2}),
             "prioridade de suporte desconhecida"),
            (lambda c: c.pop("baixa"), "sla de suporte ausente: baixa"),
            (lambda c: c["alta"].update(extra=1), "fora do catalogo"),
            (lambda c: c["alta"].update(resolucao=0), "sla de suporte invalido"),
            (lambda c: c["alta"].update(resolucao=100),
             "resolucao menor que primeira resposta"),
        ]
        for mutacao, trecho in casos:
            erros = erros_com(mutacao)
            self.assertTrue(any(trecho in e for e in erros), (trecho, erros))
        erros = self.fonte(sla_suporte_minutos="nao-e-mapa").validar_interna()
        self.assertTrue(any("mapa por prioridade" in e for e in erros))

    def test_from_dict_estrito_e_vigente_em(self):
        dados = self.fonte().to_dict()
        self.assertEqual(FonteUnica.from_dict(copy.deepcopy(dados)).hash(),
                         self.fonte().hash())
        with self.assertRaises(ValueError):
            FonteUnica.from_dict("nao-e-mapa")
        for mutacao in [
                lambda d: d.pop("oferta_centavos"),
                lambda d: d.update(campo_inventado=1),
                lambda d: d.update(versao=1.0),
                lambda d: d.update(vigente_desde=123),
                lambda d: d.update(promessa_resultado="nao"),
                lambda d: d.update(suporte_dias_semana="seg"),
                lambda d: d.update(sla_minutos={"x": 1.5}),
                lambda d: d.update(sla_suporte_minutos={"critica": 60}),
                lambda d: d.update(hash_fonte="0" * 64),
                lambda d: d.update(oferta_centavos=1, hash_fonte=None),
        ]:
            copia = copy.deepcopy(dados)
            mutacao(copia)
            if copia.get("hash_fonte") is None:
                copia.pop("hash_fonte", None)
            with self.assertRaises(ValueError, msg=str(copia)[:80]):
                FonteUnica.from_dict(copia)
        # apelido versao_fonte e hash entram, canonico manda
        apelido = copy.deepcopy(dados)
        apelido["versao_fonte"] = apelido.pop("versao")
        apelido["hash"] = apelido.pop("hash_fonte")
        self.assertEqual(FonteUnica.from_dict(apelido).versao, 1)
        self.assertEqual(self.fonte().vigente_em().utcoffset(),
                         timedelta(hours=-3))
        with self.assertRaises(ValueError):
            self.fonte(vigente_desde="2026-12-27").vigente_em()
        with self.assertRaises(ValueError):
            self.fonte(vigente_desde="lixo").vigente_em()


if __name__ == "__main__":
    unittest.main()
