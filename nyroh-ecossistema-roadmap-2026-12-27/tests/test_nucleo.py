"""Testes da camada 4, itens 14 a 18. Somente stdlib.

14 banco e auth, 15 CI, 16 autocriacao, 17 poda, 18 nucleo.
"""

import importlib.util
import json
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "nucleo", RAIZ / "src" / "nyroh_core" / "nucleo.py"
)
nucleo = importlib.util.module_from_spec(_spec)
sys.modules["nucleo"] = nucleo
_spec.loader.exec_module(nucleo)

AGORA = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)

EVIDENCIA_TESTE = {
    "tipo": "unittest",
    "comando": "python3 -m unittest discover -s tests -v",
    "referencia": "saida do CI local, item 15",
    "resultado": "passou",
    "detalhes": {"testes": 12, "falhas": 0},
}

EVIDENCIA_AUDITORIA = {
    "tipo": "revisao_independente",
    "criterio": "auditor diferente, hash e evidencia conferidos",
    "referencia": "matriz da auditoria da camada 4",
    "resultado": "aprovada",
    "detalhes": {"furos": 0},
}


class BaseTeste(unittest.TestCase):
    def setUp(self):
        self.conn = nucleo.abrir_banco()
        # Bootstrap declarado: primeiro tenant e primeiro usuario sem
        # sessao, uma vez. Depois disso tudo exige sessao valida.
        self.tenant = nucleo.criar_tenant(self.conn, "Nyroh", "nyroh")
        self.owner = nucleo.criar_usuario(
            self.conn, self.tenant, "owner@nyroh.com", "senha-owner-1", "owner"
        )
        self.token_owner = self._login("owner@nyroh.com", "senha-owner-1")
        self.outro = nucleo.criar_tenant(
            self.conn, "Outro", "outro", token_sessao=self.token_owner,
            tenant_origem_id=self.tenant, agora=AGORA,
        )
        self.admin = nucleo.criar_usuario(
            self.conn, self.tenant, "admin@nyroh.com", "senha-admin-1", "admin",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        self.token_admin = self._login("admin@nyroh.com", "senha-admin-1")
        self.member = nucleo.criar_usuario(
            self.conn, self.tenant, "member@nyroh.com", "senha-member-1", "member",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        self.token_member = self._login("member@nyroh.com", "senha-member-1")

    def _login(self, email, senha, tenant=None,
               validade_segundos=nucleo.VALIDADE_SESSAO_MAXIMA_SEGUNDOS):
        return nucleo.autenticar(
            self.conn, tenant or self.tenant, email, senha,
            validade_segundos=validade_segundos, agora=AGORA,
        )

    def _token_usuario_teste(self, email, papel="member"):
        """Usuario real mais sessao real, para papeis da autocriacao."""
        nucleo.criar_usuario(
            self.conn, self.tenant, email, "senha-forte-123", papel,
            ator_id=self.owner, token_sessao=self.token_owner,
            agora=AGORA)
        return self._login(email, "senha-forte-123")

    def tearDown(self):
        self.conn.close()


class TestMigrations(BaseTeste):
    def test_aplica_todas_e_idempotente(self):
        self.assertEqual(nucleo.versao_atual(self.conn), nucleo.VERSAO_SCHEMA)
        self.assertEqual(nucleo.aplicar_migrations(self.conn), [])

    def test_aplicacao_parcial_depois_completa(self):
        conn = nucleo.conectar()
        self.assertEqual(nucleo.aplicar_migrations(conn, ate=2), [1, 2])
        self.assertEqual(nucleo.versao_atual(conn), 2)
        resto = nucleo.aplicar_migrations(conn)
        self.assertEqual(resto, list(range(3, nucleo.VERSAO_SCHEMA + 1)))
        conn.close()

    def test_checksum_divergente_quebra(self):
        self.conn.execute(
            "UPDATE schema_migrations SET checksum = 'adulterado' WHERE versao = 1"
        )
        self.conn.commit()
        with self.assertRaises(nucleo.MigrationError):
            nucleo.aplicar_migrations(self.conn)

    def test_versao_alvo_invalida(self):
        with self.assertRaises(nucleo.MigrationError):
            nucleo.aplicar_migrations(self.conn, ate=999)


class TestAuthTenant(BaseTeste):
    def setUp(self):
        super().setUp()
        self.usuario = nucleo.criar_usuario(
            self.conn, self.tenant, "Thomas@Nyroh.com", "senha-forte-1", "owner",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )

    def test_senha_guardada_so_em_hash(self):
        linha = self.conn.execute(
            "SELECT senha_hash FROM usuarios WHERE id = ?", (self.usuario,)
        ).fetchone()
        self.assertNotIn("senha-forte-1", linha["senha_hash"])
        self.assertTrue(linha["senha_hash"].startswith("pbkdf2_sha256$"))
        self.assertTrue(nucleo.verificar_senha("senha-forte-1", linha["senha_hash"]))
        self.assertFalse(nucleo.verificar_senha("errada", linha["senha_hash"]))

    def test_login_sessao_e_revogacao(self):
        token = nucleo.autenticar(
            self.conn, self.tenant, "thomas@nyroh.com", "senha-forte-1", agora=AGORA
        )
        sessao = nucleo.validar_sessao(self.conn, self.tenant, token, agora=AGORA)
        self.assertEqual(sessao["papel"], "owner")
        guardado = self.conn.execute(
            "SELECT token_hash FROM sessoes WHERE tenant_id = ? AND usuario_id = ?",
            (self.tenant, self.usuario),
        ).fetchone()
        self.assertNotEqual(guardado["token_hash"], token)
        self.assertEqual(guardado["token_hash"], nucleo.sha256_texto(token))
        nucleo.revogar_sessao(self.conn, self.tenant, token, agora=AGORA)
        with self.assertRaises(nucleo.AuthError):
            nucleo.validar_sessao(self.conn, self.tenant, token, agora=AGORA)

    def test_senha_errada_e_sessao_expirada(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.autenticar(self.conn, self.tenant, "thomas@nyroh.com", "errada")
        token = nucleo.autenticar(
            self.conn, self.tenant, "thomas@nyroh.com", "senha-forte-1",
            validade_segundos=60, agora=AGORA,
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.validar_sessao(
                self.conn, self.tenant, token, agora=AGORA + timedelta(seconds=61)
            )

    def test_isolamento_entre_tenants(self):
        # Sem sessao nao busca nem lista, nem para revelar vazio.
        with self.assertRaises(nucleo.AuthError):
            nucleo.buscar_usuario(self.conn, self.outro, self.usuario, agora=AGORA)
        with self.assertRaises(nucleo.AuthError):
            nucleo.listar_usuarios(self.conn, self.outro, agora=AGORA)
        # Sessao do tenant nao vale no outro tenant.
        with self.assertRaises(nucleo.AuthError):
            nucleo.listar_usuarios(
                self.conn, self.outro, token_sessao=self.token_owner, agora=AGORA
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.buscar_usuario(
                self.conn, self.outro, self.usuario,
                token_sessao=self.token_owner, agora=AGORA,
            )
        token = nucleo.autenticar(
            self.conn, self.tenant, "thomas@nyroh.com", "senha-forte-1", agora=AGORA
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.validar_sessao(self.conn, self.outro, token, agora=AGORA)
        with self.assertRaises(nucleo.AuthError):
            nucleo.autenticar(self.conn, self.outro, "thomas@nyroh.com", "senha-forte-1")

    def test_mesmo_email_em_tenants_diferentes_e_duplicado_no_mesmo(self):
        nucleo.criar_usuario(self.conn, self.outro, "thomas@nyroh.com", "outra-senha-123", "owner")
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "thomas@nyroh.com", "x-senha", "viewer",
                ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
            )

    def test_criar_owner_exige_owner_autorizado(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "novo-owner@nyroh.com", "senha-forte-123", "owner"
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "novo-owner@nyroh.com", "senha-forte-123", "owner",
                ator_id=self.member, token_sessao=self.token_member, agora=AGORA,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "novo-owner@nyroh.com", "senha-forte-123", "owner",
                ator_id=self.admin, token_sessao=self.token_admin, agora=AGORA,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "novo-admin@nyroh.com", "senha-forte-123", "admin",
                ator_id=self.admin, token_sessao=self.token_admin, agora=AGORA,
            )
        criado_por_admin = nucleo.criar_usuario(
            self.conn, self.tenant, "novo-member@nyroh.com", "senha-forte-123", "member",
            ator_id=self.admin, token_sessao=self.token_admin, agora=AGORA,
        )
        self.assertEqual(
            nucleo.buscar_usuario(
                self.conn, self.tenant, criado_por_admin,
                token_sessao=self.token_admin, agora=AGORA,
            )["papel"],
            "member",
        )
        novo_owner = nucleo.criar_usuario(
            self.conn, self.tenant, "novo-owner@nyroh.com", "senha-forte-123", "owner",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        self.assertEqual(
            nucleo.buscar_usuario(
                self.conn, self.tenant, novo_owner,
                token_sessao=self.token_owner, agora=AGORA,
            )["papel"], "owner"
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_tenant(self.conn, "Novo", "novo")
        tenant_novo = nucleo.criar_tenant(
            self.conn, "Novo", "novo", token_sessao=self.token_owner,
            tenant_origem_id=self.tenant, agora=AGORA,
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, tenant_novo, "viewer@novo.com", "senha-forte-123", "viewer"
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, tenant_novo, "owner@novo.com", "senha-forte-123", "owner",
                token_sessao=self.token_owner, agora=AGORA,
            )
        primeiro = nucleo.criar_usuario(
            self.conn, tenant_novo, "owner@novo.com", "senha-forte-123", "owner"
        )
        token_primeiro = nucleo.autenticar(
            self.conn, tenant_novo, "owner@novo.com", "senha-forte-123", agora=AGORA
        )
        self.assertIsNotNone(nucleo.buscar_usuario(
            self.conn, tenant_novo, primeiro,
            token_sessao=token_primeiro, agora=AGORA,
        ))
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, tenant_novo, "segundo@novo.com", "senha-forte-123", "owner"
            )

    def test_papeis_e_permissoes(self):
        self.assertTrue(nucleo.tem_permissao("owner", "backup"))
        self.assertTrue(nucleo.tem_permissao("owner", "restaurar"))
        self.assertTrue(nucleo.tem_permissao("owner", "podar"))
        self.assertTrue(nucleo.tem_permissao("admin", "podar"))
        self.assertFalse(nucleo.tem_permissao("member", "publicar"))
        self.assertFalse(nucleo.tem_permissao("member", "podar"))
        self.assertFalse(nucleo.tem_permissao("admin", "backup"))
        self.assertFalse(nucleo.tem_permissao("admin", "restaurar"))
        self.assertFalse(nucleo.tem_permissao("viewer", "publicar"))
        self.assertTrue(nucleo.tem_permissao("owner", "criar_owner"))
        self.assertTrue(nucleo.tem_permissao("owner", "criar_tenant"))
        self.assertTrue(nucleo.tem_permissao("owner", "listar_usuarios"))
        self.assertTrue(nucleo.tem_permissao("admin", "listar_usuarios"))
        self.assertFalse(nucleo.tem_permissao("admin", "criar_tenant"))
        self.assertFalse(nucleo.tem_permissao("member", "listar_usuarios"))
        self.assertFalse(nucleo.tem_permissao("viewer", "listar_usuarios"))
        self.assertTrue(nucleo.tem_permissao("owner", "aprovar"))
        self.assertTrue(nucleo.tem_permissao("admin", "promover"))
        self.assertTrue(nucleo.tem_permissao("admin", "aprovar"))
        self.assertFalse(nucleo.tem_permissao("admin", "criar_owner"))
        self.assertFalse(nucleo.tem_permissao("member", "promover"))
        self.assertFalse(nucleo.tem_permissao("member", "aprovar"))
        self.assertFalse(nucleo.tem_permissao("viewer", "escrever"))
        with self.assertRaises(nucleo.AuthError):
            nucleo.exigir_permissao("viewer", "escrever")
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(self.conn, self.tenant, "a@b.com", "senha-forte-123", "superuser")


class TestBackupRestore(unittest.TestCase):
    def test_backup_restore_com_dado_e_schema(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta) / "banco.db"
            backup = Path(pasta) / "backup.db"
            restaurado = Path(pasta) / "restaurado.db"
            conn = nucleo.abrir_banco(origem)
            tenant = nucleo.criar_tenant(conn, "Nyroh", "nyroh")
            nucleo.criar_usuario(conn, tenant, "a@nyroh.com", "senha-forte-123", "owner")
            token_owner = nucleo.autenticar(
                conn, tenant, "a@nyroh.com", "senha-forte-123",
                validade_segundos=nucleo.VALIDADE_SESSAO_MAXIMA_SEGUNDOS, agora=AGORA,
            )
            conn.close()

            with self.assertRaises(nucleo.AuthError):
                nucleo.backup_banco(origem, backup, tenant_id=tenant, agora=AGORA)
            with self.assertRaises(nucleo.AuthError):
                nucleo.backup_banco(
                    origem, backup, tenant_id=tenant,
                    token_sessao="token-invalido", agora=AGORA,
                )
            self.assertFalse(backup.exists())
            info = nucleo.backup_banco(
                origem, backup, tenant_id=tenant,
                token_sessao=token_owner, agora=AGORA,
            )
            self.assertEqual(info["sha256"], nucleo.sha256_arquivo(backup))
            self.assertGreater(info["bytes"], 0)
            with self.assertRaises(nucleo.NucleoError):
                nucleo.backup_banco(
                    origem, backup, tenant_id=tenant,
                    token_sessao=token_owner, agora=AGORA,
                )

            with self.assertRaises(nucleo.AuthError):
                nucleo.restaurar_banco(
                    backup, restaurado, tenant_id=tenant, agora=AGORA
                )
            with self.assertRaises(nucleo.AuthError):
                nucleo.restaurar_banco(
                    backup, restaurado, tenant_id=tenant,
                    token_sessao="token-invalido", agora=AGORA,
                )
            self.assertFalse(restaurado.exists())
            info_restore = nucleo.restaurar_banco(
                backup, restaurado, tenant_id=tenant,
                token_sessao=token_owner, agora=AGORA,
            )
            self.assertEqual(info_restore["versao_schema"], nucleo.VERSAO_SCHEMA)
            conn2 = nucleo.abrir_banco(restaurado)
            with self.assertRaises(nucleo.AuthError):
                nucleo.listar_usuarios(conn2, tenant, agora=AGORA)
            usuarios = nucleo.listar_usuarios(
                conn2, tenant, token_sessao=token_owner, agora=AGORA
            )
            self.assertEqual([u["email"] for u in usuarios], ["a@nyroh.com"])
            token = nucleo.autenticar(conn2, tenant, "a@nyroh.com", "senha-forte-123")
            self.assertEqual(nucleo.validar_sessao(conn2, tenant, token)["papel"], "owner")
            conn2.close()


class TestAutocriacao(BaseTeste):
    def setUp(self):
        super().setUp()
        self.token_executor = self._token_usuario_teste(
            "executor-b@nyroh.com")
        self.token_auditor = self._token_usuario_teste(
            "auditor-c@nyroh.com")

    def _registro_pronto(self):
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "script follow", "script", "print('ok')",
            token_sessao=self.token_member, agora=AGORA)
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True, dict(EVIDENCIA_TESTE),
            token_sessao=self.token_executor, agora=AGORA)
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA),
            token_sessao=self.token_auditor, agora=AGORA)
        return registro

    def test_ciclo_completo_com_aprovacao_uso_unico(self):
        registro = self._registro_pronto()
        estado = nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(estado["estado"], "auditado")
        self.assertEqual(estado["hash_conteudo"], nucleo.sha256_texto("print('ok')"))
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            self.owner, validade_segundos=600, agora=AGORA, token_sessao=self.token_owner,
        )
        guardado = self.conn.execute("SELECT token_hash FROM aprovacoes").fetchone()
        self.assertNotEqual(guardado["token_hash"], token)
        nucleo.promover_autocriacao(
            self.conn, self.tenant, registro, token, agora=AGORA, ator_id=self.admin, token_sessao=self.token_admin
        )
        self.assertEqual(
            nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)["estado"],
            "promovido",
        )
        with self.assertRaises(nucleo.AprovacaoError):
            nucleo.consumir_aprovacao(
                self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro, token,
                agora=AGORA, token_sessao=self.token_admin,
            )
        eventos = [e["evento"] for e in nucleo.eventos_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)]
        self.assertEqual(eventos, ["registrado", "teste", "auditoria", "promovido"])

    def test_auditor_igual_autor_ou_executor_barra(self):
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self.token_member, agora=AGORA)
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True, dict(EVIDENCIA_TESTE),
            token_sessao=self.token_executor, agora=AGORA)
        for token_auditor in (self.token_member, self.token_executor):
            with self.assertRaises(nucleo.AutocriacaoError):
                nucleo.registrar_auditoria_autocriacao_com_sessao(
                    self.conn, self.tenant, registro, True,
                    dict(EVIDENCIA_AUDITORIA),
                    token_sessao=token_auditor, agora=AGORA,
                )

    def test_promocao_sem_teste_ou_auditoria_barra(self):
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self.token_member, agora=AGORA)
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro, self.owner, agora=AGORA, token_sessao=self.token_owner
        )
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.promover_autocriacao(
                self.conn, self.tenant, registro, token, agora=AGORA, ator_id=self.admin, token_sessao=self.token_admin
            )

    def test_aprovacao_expirada_e_escopo_errado(self):
        registro = self._registro_pronto()
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            self.owner, validade_segundos=60, agora=AGORA, token_sessao=self.token_owner,
        )
        with self.assertRaises(nucleo.AprovacaoError):
            nucleo.promover_autocriacao(
                self.conn, self.tenant, registro, token,
                agora=AGORA + timedelta(seconds=61), ator_id=self.admin, token_sessao=self.token_admin,
            )
        with self.assertRaises(nucleo.AprovacaoError):
            nucleo.emitir_aprovacao(
                self.conn, self.tenant, "outro_escopo", registro, self.owner,
                agora=AGORA, token_sessao=self.token_owner,
            )
        token2 = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            self.owner, agora=AGORA, token_sessao=self.token_owner,
        )
        with self.assertRaises(nucleo.AprovacaoError):
            nucleo.consumir_aprovacao(
                self.conn, self.tenant, "outro_escopo", registro, token2,
                agora=AGORA, token_sessao=self.token_admin,
            )
        nucleo.promover_autocriacao(
            self.conn, self.tenant, registro, token2, agora=AGORA,
            ator_id=self.admin, token_sessao=self.token_admin,
        )

    def test_revogacao_sem_apagar_e_duplicado_barra(self):
        registro = self._registro_pronto()
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro, self.owner, agora=AGORA, token_sessao=self.token_owner
        )
        nucleo.promover_autocriacao(
            self.conn, self.tenant, registro, token, agora=AGORA, ator_id=self.admin, token_sessao=self.token_admin
        )
        nucleo.revogar_autocriacao(
            self.conn, self.tenant, registro, "admin@nyroh.com",
            "substituido pela v2", agora=AGORA, token_sessao=self.token_admin,
        )
        estado = nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(estado["estado"], "revogado")
        self.assertEqual(estado["motivo_revogacao"], "substituido pela v2")
        total = self.conn.execute(
            "SELECT COUNT(*) AS n FROM autocriacao_registros"
        ).fetchone()["n"]
        self.assertEqual(total, 1)
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.registrar_autocriacao_com_sessao(
                self.conn, self.tenant, "copia", "script", "print('ok')",
                token_sessao=self.token_member, agora=AGORA)

    def test_evidencia_estruturada_obrigatoria_e_relida(self):
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self.token_member, agora=AGORA)
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.registrar_teste_autocriacao_com_sessao(
                self.conn, self.tenant, registro, True, "rodou e passou",
                token_sessao=self.token_executor, agora=AGORA)
        incompleta = dict(EVIDENCIA_TESTE)
        del incompleta["comando"]
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.registrar_teste_autocriacao_com_sessao(
                self.conn, self.tenant, registro, True, incompleta,
                token_sessao=self.token_executor, agora=AGORA)
        divergente = dict(EVIDENCIA_TESTE, resultado="falhou")
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.registrar_teste_autocriacao_com_sessao(
                self.conn, self.tenant, registro, True, divergente,
                token_sessao=self.token_executor, agora=AGORA)
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True, dict(EVIDENCIA_TESTE),
            token_sessao=self.token_executor, agora=AGORA)
        with self.assertRaises(nucleo.AutocriacaoError):
            nucleo.registrar_auditoria_autocriacao_com_sessao(
                self.conn, self.tenant, registro, True, "olhei e aprovei",
                token_sessao=self.token_auditor, agora=AGORA)
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA),
            token_sessao=self.token_auditor, agora=AGORA)
        estado = nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(estado["teste_evidencia"]["comando"], EVIDENCIA_TESTE["comando"])
        self.assertEqual(estado["teste_evidencia"]["resultado"], "passou")
        self.assertEqual(estado["auditoria_evidencia"]["criterio"], EVIDENCIA_AUDITORIA["criterio"])
        self.assertEqual(estado["auditoria_evidencia"]["resultado"], "aprovada")
        eventos = nucleo.eventos_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(eventos[1]["detalhe"]["evidencia"]["tipo"], "unittest")
        self.assertEqual(eventos[2]["detalhe"]["evidencia"]["tipo"], "revisao_independente")

    def test_autoaprovacao_proibida_e_aprovar_exige_permissao(self):
        autor = nucleo.criar_usuario(
            self.conn, self.tenant, "autor@nyroh.com", "senha-forte-123", "admin",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        executor = nucleo.criar_usuario(
            self.conn, self.tenant, "executor@nyroh.com", "senha-forte-123", "admin",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        auditor = nucleo.criar_usuario(
            self.conn, self.tenant, "auditor@nyroh.com", "senha-forte-123", "admin",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self._login("autor@nyroh.com", "senha-forte-123"), agora=AGORA)
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_TESTE),
            token_sessao=self._login("executor@nyroh.com", "senha-forte-123"),
            agora=AGORA,
        )
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA),
            token_sessao=self._login("auditor@nyroh.com", "senha-forte-123"),
            agora=AGORA,
        )
        tokens_aprovadores = {
            autor: self._login("autor@nyroh.com", "senha-forte-123"),
            executor: self._login("executor@nyroh.com", "senha-forte-123"),
            auditor: self._login("auditor@nyroh.com", "senha-forte-123"),
        }
        for aprovador, token_aprovador in tokens_aprovadores.items():
            with self.assertRaises(nucleo.AprovacaoError):
                nucleo.emitir_aprovacao(
                    self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
                    aprovador, agora=AGORA, token_sessao=token_aprovador,
                )
        with self.assertRaises(nucleo.AuthError):
            nucleo.emitir_aprovacao(
                self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
                self.member, agora=AGORA, token_sessao=self.token_member,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.emitir_aprovacao(
                self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
                "thomas", agora=AGORA, token_sessao=self.token_owner,
            )
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            self.owner, agora=AGORA, token_sessao=self.token_owner,
        )
        self.assertTrue(token)

    def test_promover_exige_permissao_e_nao_consome_em_tentativa_barrada(self):
        autor = nucleo.criar_usuario(
            self.conn, self.tenant, "autor2@nyroh.com", "senha-forte-123", "admin",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self._login("autor2@nyroh.com", "senha-forte-123"), agora=AGORA)
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True, dict(EVIDENCIA_TESTE),
            token_sessao=self.token_executor, agora=AGORA)
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA),
            token_sessao=self.token_auditor, agora=AGORA)
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            self.owner, agora=AGORA, token_sessao=self.token_owner,
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.promover_autocriacao(
                self.conn, self.tenant, registro, token, agora=AGORA
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.promover_autocriacao(
                self.conn, self.tenant, registro, token, agora=AGORA,
                ator_id=self.member, token_sessao=self.token_member,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.promover_autocriacao(
                self.conn, self.tenant, registro, token, agora=AGORA,
                ator_id=autor,
                token_sessao=self._login("autor2@nyroh.com", "senha-forte-123"),
            )
        nucleo.promover_autocriacao(
            self.conn, self.tenant, registro, token, agora=AGORA, ator_id=self.admin, token_sessao=self.token_admin
        )
        self.assertEqual(
            nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)["estado"],
            "promovido",
        )
        eventos = nucleo.eventos_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(eventos[-1]["detalhe"]["aprovador"], "owner@nyroh.com")
        self.assertEqual(eventos[-1]["detalhe"]["promotor"], "admin@nyroh.com")

    def test_isolamento_autocriacao_entre_tenants(self):
        registro = self._registro_pronto()
        with self.assertRaises(nucleo.AuthError):
            nucleo.estado_autocriacao(
                self.conn, self.outro, registro,
                token_sessao=self.token_owner, agora=AGORA)


class TestIndice(BaseTeste):
    def test_publicar_supera_anterior_sem_apagar(self):
        v1 = nucleo.publicar_indice(self.conn, self.tenant, "oferta", "texto v1", agora=AGORA, token_sessao=self.token_owner)
        v2 = nucleo.publicar_indice(
            self.conn, self.tenant, "oferta", "texto v2", motivo="preco novo",
            agora=AGORA, token_sessao=self.token_owner,
        )
        vigente = nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "oferta",
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(vigente["id"], v2)
        self.assertEqual(vigente["substitui_id"], v1)
        historico = nucleo.historico_indice(
                self.conn, self.tenant, "oferta",
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual([h["estado"] for h in historico], ["superado", "vigente"])
        self.assertEqual(historico[0]["motivo"], "preco novo")
        self.assertIsNotNone(historico[0]["superado_em"])

    def test_conteudo_igual_nao_gera_versao(self):
        v1 = nucleo.publicar_indice(self.conn, self.tenant, "chave", "mesmo", agora=AGORA, token_sessao=self.token_owner)
        v2 = nucleo.publicar_indice(self.conn, self.tenant, "chave", "mesmo", agora=AGORA, token_sessao=self.token_owner)
        self.assertEqual(v1, v2)
        self.assertEqual(len(nucleo.historico_indice(
                self.conn, self.tenant, "chave",
                token_sessao=self.token_owner, agora=AGORA)), 1)

    def test_poda_manual_sem_apagar_e_isolamento(self):
        nucleo.publicar_indice(self.conn, self.tenant, "chave", "valor", agora=AGORA, token_sessao=self.token_owner)
        self.assertEqual(
            nucleo.podar_indice(self.conn, self.tenant, "chave", "fora de uso", agora=AGORA, token_sessao=self.token_owner), 1
        )
        self.assertIsNone(nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "chave",
                token_sessao=self.token_owner, agora=AGORA))
        historico = nucleo.historico_indice(
                self.conn, self.tenant, "chave",
                token_sessao=self.token_owner, agora=AGORA)
        self.assertEqual(len(historico), 1)
        self.assertEqual(historico[0]["estado"], "superado")
        with self.assertRaises(nucleo.AuthError):
            nucleo.historico_indice(
                self.conn, self.outro, "chave",
                token_sessao=self.token_owner, agora=AGORA)

    def test_poda_legado_real_por_manifesto_arquivo_sem_apagar(self):
        with tempfile.TemporaryDirectory() as pasta_texto:
            pasta = Path(pasta_texto)
            atual = pasta / "atual.py"
            mudado = pasta / "mudado.py"
            novo = pasta / "novo.py"
            atual.write_text("atual\n", encoding="utf-8")
            mudado.write_text("versao nova\n", encoding="utf-8")
            novo.write_text("novo\n", encoding="utf-8")
            manifesto = {
                "algoritmo": "sha256",
                "arquivos": {
                    nome: {
                        "sha256": nucleo.sha256_arquivo(pasta / nome),
                        "bytes": (pasta / nome).stat().st_size,
                    }
                    for nome in ("atual.py", "mudado.py", "novo.py")
                },
            }
            caminho_manifesto = pasta / "manifesto.json"
            caminho_manifesto.write_text(
                json.dumps(manifesto, indent=2, sort_keys=True), encoding="utf-8"
            )
            nucleo.publicar_indice_arquivo(
                self.conn, self.tenant, "atual.py",
                nucleo.sha256_arquivo(atual), agora=AGORA, token_sessao=self.token_owner,
            )
            nucleo.publicar_indice_arquivo(
                self.conn, self.tenant, "mudado.py",
                nucleo.sha256_texto("versao velha\n"), agora=AGORA, token_sessao=self.token_owner,
            )
            nucleo.publicar_indice(
                self.conn, self.tenant, "arquivo:removido.py",
                nucleo.sha256_texto("removido\n"), agora=AGORA, token_sessao=self.token_owner,
            )
            nucleo.publicar_indice(
                self.conn, self.tenant, "oferta", "texto vigente",
                agora=AGORA, token_sessao=self.token_owner,
            )
            relatorio = nucleo.podar_indice_legado_por_manifesto(
                self.conn, self.tenant, caminho_manifesto,
                "legado fora do manifesto vigente", raiz=pasta, agora=AGORA, token_sessao=self.token_owner,
            )
            self.assertEqual(relatorio["mantidos"], ["atual.py"])
            self.assertEqual(relatorio["podados"], ["mudado.py", "removido.py"])
            self.assertEqual(relatorio["ausentes_no_manifesto"], ["removido.py"])
            self.assertEqual(relatorio["hash_divergente"], ["mudado.py"])
            self.assertEqual(relatorio["no_manifesto_sem_indice"], ["novo.py"])
            self.assertEqual(relatorio["vigentes_antes"], 3)
            self.assertEqual(relatorio["vigentes_depois"], 1)
            self.assertEqual(relatorio["apagados"], 0)
            self.assertEqual(
                relatorio["manifesto_sha256"], nucleo.sha256_arquivo(caminho_manifesto)
            )
            self.assertIsNotNone(
                nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "arquivo:atual.py",
                token_sessao=self.token_owner, agora=AGORA)
            )
            self.assertIsNone(
                nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "arquivo:mudado.py",
                token_sessao=self.token_owner, agora=AGORA)
            )
            historico = nucleo.historico_indice(
                self.conn, self.tenant, "arquivo:removido.py",
                token_sessao=self.token_owner, agora=AGORA
            )
            self.assertEqual(len(historico), 1)
            self.assertEqual(historico[0]["estado"], "superado")
            self.assertIn(relatorio["manifesto_sha256"], historico[0]["motivo"])
            self.assertIsNotNone(
                nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "oferta",
                token_sessao=self.token_owner, agora=AGORA)
            )
            self.assertTrue(atual.is_file() and mudado.is_file() and novo.is_file())

    def test_poda_legado_manifesto_invalido_nao_poda_nada(self):
        with tempfile.TemporaryDirectory() as pasta_texto:
            pasta = Path(pasta_texto)
            real = pasta / "real.py"
            real.write_text("real\n", encoding="utf-8")
            nucleo.publicar_indice_arquivo(
                self.conn, self.tenant, "real.py",
                nucleo.sha256_arquivo(real), agora=AGORA, token_sessao=self.token_owner,
            )
            vazio = pasta / "vazio.json"
            vazio.write_text(json.dumps({"arquivos": {}}), encoding="utf-8")
            with self.assertRaises(nucleo.IndiceError):
                nucleo.podar_indice_legado_por_manifesto(
                    self.conn, self.tenant, vazio, "poda", raiz=pasta, agora=AGORA, token_sessao=self.token_owner
                )
            divergente = pasta / "divergente.json"
            divergente.write_text(
                json.dumps({"arquivos": {"real.py": {"sha256": "0" * 64, "bytes": 5}}}),
                encoding="utf-8",
            )
            with self.assertRaises(nucleo.IndiceError):
                nucleo.podar_indice_legado_por_manifesto(
                    self.conn, self.tenant, divergente, "poda", raiz=pasta, agora=AGORA, token_sessao=self.token_owner
                )
            with self.assertRaises(nucleo.IndiceError):
                nucleo.podar_indice_legado_por_manifesto(
                    self.conn, self.tenant, pasta / "ausente.json", "poda",
                    raiz=pasta, agora=AGORA, token_sessao=self.token_owner,
                )
            self.assertIsNotNone(
                nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "arquivo:real.py",
                token_sessao=self.token_owner, agora=AGORA)
            )
            self.assertTrue(real.is_file())


class TestSessaoAcoesSensiveis(BaseTeste):
    def test_criar_usuario_exige_sessao_valida_do_tenant(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "sem-token@nyroh.com", "senha-forte-123",
                "member", ator_id=self.owner, agora=AGORA,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "token-ruim@nyroh.com", "senha-forte-123",
                "member", ator_id=self.owner,
                token_sessao="token-invalido", agora=AGORA,
            )
        token_curto = self._login(
            "owner@nyroh.com", "senha-owner-1", validade_segundos=60
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "expirado@nyroh.com", "senha-forte-123",
                "member", ator_id=self.owner, token_sessao=token_curto,
                agora=AGORA + timedelta(seconds=61),
            )
        nucleo.criar_usuario(
            self.conn, self.outro, "owner@outro.com", "senha-forte-123", "owner"
        )
        token_outro = self._login(
            "owner@outro.com", "senha-forte-123", tenant=self.outro
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "cruzado@nyroh.com", "senha-forte-123",
                "member", token_sessao=token_outro, agora=AGORA,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_usuario(
                self.conn, self.tenant, "ator-trocado@nyroh.com", "senha-forte-123",
                "member", ator_id=self.admin,
                token_sessao=self.token_owner, agora=AGORA,
            )
        emails = [u["email"] for u in nucleo.listar_usuarios(
            self.conn, self.tenant, token_sessao=self.token_owner, agora=AGORA
        )]
        self.assertNotIn("sem-token@nyroh.com", emails)
        self.assertNotIn("cruzado@nyroh.com", emails)

    def test_publicar_podar_revogar_exigem_sessao_e_permissao(self):
        with self.assertRaises(nucleo.AuthError):
            nucleo.publicar_indice(
                self.conn, self.tenant, "chave", "valor", agora=AGORA
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.publicar_indice(
                self.conn, self.tenant, "chave", "valor", agora=AGORA,
                token_sessao=self.token_member,
            )
        nucleo.publicar_indice(
            self.conn, self.tenant, "chave", "valor", agora=AGORA,
            token_sessao=self.token_admin,
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.podar_indice(
                self.conn, self.tenant, "chave", "motivo", agora=AGORA,
                token_sessao=self.token_member,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.podar_indice(
                self.conn, self.tenant, "chave", "motivo", agora=AGORA
            )
        self.assertIsNotNone(
            nucleo.buscar_indice_vigente(
                self.conn, self.tenant, "chave",
                token_sessao=self.token_owner, agora=AGORA)
        )
        self.assertEqual(
            nucleo.podar_indice(
                self.conn, self.tenant, "chave", "motivo", agora=AGORA,
                token_sessao=self.token_admin,
            ),
            1,
        )
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self.token_member, agora=AGORA)
        with self.assertRaises(nucleo.AuthError):
            nucleo.revogar_autocriacao(
                self.conn, self.tenant, registro, "admin@nyroh.com",
                "motivo", agora=AGORA,
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.revogar_autocriacao(
                self.conn, self.tenant, registro, "member@nyroh.com",
                "motivo", agora=AGORA, token_sessao=self.token_member,
            )
        nucleo.revogar_autocriacao(
            self.conn, self.tenant, registro, self.admin, "motivo",
            agora=AGORA, token_sessao=self.token_admin,
        )
        self.assertEqual(
            nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)["estado"],
            "revogado",
        )

    def test_aprovar_promover_exigem_sessao_e_catalogo_fechado(self):
        self.assertEqual(
            set(nucleo.CATALOGO_ESCOPOS_APROVACAO), {nucleo.ESCOPO_PROMOVER}
        )
        self.assertEqual(nucleo.ESCOPOS_APROVACAO, (nucleo.ESCOPO_PROMOVER,))
        registro = nucleo.registrar_autocriacao_com_sessao(
            self.conn, self.tenant, "peca", "script", "print('ok')",
            token_sessao=self.token_member, agora=AGORA)
        nucleo.registrar_teste_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_TESTE),
            token_sessao=self._token_usuario_teste(
                "executor-b@nyroh.com"), agora=AGORA)
        nucleo.registrar_auditoria_autocriacao_com_sessao(
            self.conn, self.tenant, registro, True,
            dict(EVIDENCIA_AUDITORIA),
            token_sessao=self._token_usuario_teste(
                "auditor-c@nyroh.com"), agora=AGORA)
        with self.assertRaises(nucleo.AuthError):
            nucleo.emitir_aprovacao(
                self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
                self.owner, agora=AGORA,
            )
        for escopo in ("", "promover", "outro_escopo", "PROMOVER_AUTOCRIACAO"):
            with self.assertRaises(nucleo.AprovacaoError):
                nucleo.emitir_aprovacao(
                    self.conn, self.tenant, escopo, registro, self.owner,
                    agora=AGORA, token_sessao=self.token_owner,
                )
        token = nucleo.emitir_aprovacao(
            self.conn, self.tenant, nucleo.ESCOPO_PROMOVER, registro,
            self.owner, agora=AGORA, token_sessao=self.token_owner,
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.promover_autocriacao(
                self.conn, self.tenant, registro, token, agora=AGORA,
                ator_id=self.admin,
            )
        nucleo.promover_autocriacao(
            self.conn, self.tenant, registro, token, agora=AGORA,
            ator_id=self.admin, token_sessao=self.token_admin,
        )
        self.assertEqual(
            nucleo.estado_autocriacao(
                self.conn, self.tenant, registro,
                token_sessao=self.token_owner, agora=AGORA)["estado"],
            "promovido",
        )




class TestVolta3TenantListaTetoBootstrap(BaseTeste):
    def test_criar_tenant_exige_sessao_owner(self):
        # Sem sessao, sem tenant de origem, sessao invalida, admin e
        # member barram sem criar tenant.
        for kwargs in (
            {},
            {"tenant_origem_id": self.tenant, "agora": AGORA},
            {"token_sessao": "invalido", "tenant_origem_id": self.tenant,
             "agora": AGORA},
            {"token_sessao": self.token_admin,
             "tenant_origem_id": self.tenant, "agora": AGORA},
            {"token_sessao": self.token_member,
             "tenant_origem_id": self.tenant, "agora": AGORA},
            {"token_sessao": self.token_owner,
             "tenant_origem_id": self.outro, "agora": AGORA},
        ):
            with self.assertRaises(nucleo.AuthError):
                nucleo.criar_tenant(self.conn, "Invasor", "invasor", **kwargs)
        total = self.conn.execute(
            "SELECT COUNT(*) AS n FROM tenants WHERE slug = 'invasor'"
        ).fetchone()["n"]
        self.assertEqual(total, 0)
        criado = nucleo.criar_tenant(
            self.conn, "Filho", "filho", token_sessao=self.token_owner,
            tenant_origem_id=self.tenant, agora=AGORA,
        )
        self.assertGreater(criado, 0)
        # Bootstrap nao reabre nem com token: tenant novo sem usuario
        # continua exigindo sessao para criar outro tenant.
        with self.assertRaises(nucleo.AuthError):
            nucleo.criar_tenant(self.conn, "Neto", "neto")

    def test_listar_usuarios_exige_sessao_e_permissao(self):
        viewer = nucleo.criar_usuario(
            self.conn, self.tenant, "viewer@nyroh.com", "senha-forte-123", "viewer",
            ator_id=self.owner, token_sessao=self.token_owner, agora=AGORA,
        )
        token_viewer = self._login("viewer@nyroh.com", "senha-forte-123")
        for token in (None, "", "invalido", self.token_member, token_viewer):
            with self.assertRaises(nucleo.AuthError):
                nucleo.listar_usuarios(
                    self.conn, self.tenant, token_sessao=token, agora=AGORA
                )
        for token in (self.token_owner, self.token_admin):
            emails = [u["email"] for u in nucleo.listar_usuarios(
                self.conn, self.tenant, token_sessao=token, agora=AGORA
            )]
            self.assertIn("owner@nyroh.com", emails)
            self.assertIn("viewer@nyroh.com", emails)
        # Viewer busca a si mesmo, nao busca outro.
        self.assertEqual(
            nucleo.buscar_usuario(
                self.conn, self.tenant, viewer,
                token_sessao=token_viewer, agora=AGORA,
            )["email"],
            "viewer@nyroh.com",
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.buscar_usuario(
                self.conn, self.tenant, self.owner,
                token_sessao=token_viewer, agora=AGORA,
            )

    def test_teto_validade_sessao_emissao_e_conferencia(self):
        self.assertEqual(nucleo.VALIDADE_SESSAO_PADRAO_SEGUNDOS, 8 * 3600)
        self.assertEqual(nucleo.VALIDADE_SESSAO_MAXIMA_SEGUNDOS, 24 * 3600)
        for validade in (0, -1, 24 * 3600 + 1, 30 * 24 * 3600, True, "3600"):
            with self.assertRaises(nucleo.AuthError):
                nucleo.autenticar(
                    self.conn, self.tenant, "owner@nyroh.com",
                    "senha-owner-1", validade_segundos=validade, agora=AGORA,
                )
        token_maximo = nucleo.autenticar(
            self.conn, self.tenant, "owner@nyroh.com", "senha-owner-1",
            validade_segundos=nucleo.VALIDADE_SESSAO_MAXIMA_SEGUNDOS,
            agora=AGORA,
        )
        self.assertEqual(
            nucleo.validar_sessao(
                self.conn, self.tenant, token_maximo,
                agora=AGORA + timedelta(hours=23),
            )["papel"],
            "owner",
        )
        with self.assertRaises(nucleo.AuthError):
            nucleo.validar_sessao(
                self.conn, self.tenant, token_maximo,
                agora=AGORA + timedelta(hours=24, seconds=1),
            )
        # Sessao gravada acima do teto, caminho antigo ou manual, nao
        # valida mesmo dentro da janela gravada.
        token_legado = "token-legado-acima-do-teto"
        self.conn.execute(
            "INSERT INTO sessoes "
            "(tenant_id, usuario_id, token_hash, criada_em, expira_em) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                self.tenant, self.owner, nucleo.sha256_texto(token_legado),
                AGORA.isoformat(), (AGORA + timedelta(days=30)).isoformat(),
            ),
        )
        self.conn.commit()
        with self.assertRaises(nucleo.AuthError):
            nucleo.validar_sessao(
                self.conn, self.tenant, token_legado, agora=AGORA
            )
        with self.assertRaises(nucleo.AuthError):
            nucleo.listar_usuarios(
                self.conn, self.tenant, token_sessao=token_legado, agora=AGORA
            )

    def test_bootstrap_trava_declarada_e_corrida(self):
        self.assertIn("BEGIN IMMEDIATE", nucleo.BOOTSTRAP_TRAVA["mecanismo"])
        self.assertIn("primeiro tenant", nucleo.BOOTSTRAP_TRAVA["escopo"])
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "corrida.db"
            conn = nucleo.abrir_banco(caminho)
            conn.close()
            resultados = []
            largada = threading.Barrier(2)

            def tentar_bootstrap_tenant(slug):
                conexao = nucleo.conectar(caminho)
                try:
                    largada.wait(timeout=10)
                    resultados.append((
                        "ok",
                        nucleo.criar_tenant(conexao, slug, slug),
                    ))
                except Exception as erro:
                    resultados.append(("erro", type(erro).__name__))
                finally:
                    conexao.close()

            fios = [
                threading.Thread(
                    target=tentar_bootstrap_tenant, args=(f"tenant-{i}",)
                )
                for i in range(2)
            ]
            for fio in fios:
                fio.start()
            for fio in fios:
                fio.join(timeout=30)
            self.assertEqual(
                sorted(tipo for tipo, _ in resultados), ["erro", "ok"]
            )
            conn = nucleo.conectar(caminho)
            total_tenants = conn.execute(
                "SELECT COUNT(*) AS n FROM tenants"
            ).fetchone()["n"]
            self.assertEqual(total_tenants, 1)
            tenant = conn.execute("SELECT id FROM tenants").fetchone()["id"]
            conn.close()

            resultados.clear()
            largada = threading.Barrier(2)

            def tentar_bootstrap_usuario(email):
                conexao = nucleo.conectar(caminho)
                try:
                    largada.wait(timeout=10)
                    resultados.append((
                        "ok",
                        nucleo.criar_usuario(
                            conexao, tenant, email, "senha-forte-123", "owner"
                        ),
                    ))
                except Exception as erro:
                    resultados.append(("erro", type(erro).__name__))
                finally:
                    conexao.close()

            fios = [
                threading.Thread(
                    target=tentar_bootstrap_usuario,
                    args=(f"owner{i}@corrida.com",),
                )
                for i in range(2)
            ]
            for fio in fios:
                fio.start()
            for fio in fios:
                fio.join(timeout=30)
            self.assertEqual(
                sorted(tipo for tipo, _ in resultados), ["erro", "ok"]
            )
            conn = nucleo.conectar(caminho)
            total_usuarios = conn.execute(
                "SELECT COUNT(*) AS n FROM usuarios WHERE tenant_id = ?",
                (tenant,),
            ).fetchone()["n"]
            self.assertEqual(total_usuarios, 1)
            conn.close()


class TestBaseTokens(unittest.TestCase):
    def test_manifesto_base_derivado_de_arquivos_reais_sem_itens(self):
        manifesto = nucleo.manifesto_base(RAIZ)
        self.assertNotIn("itens", manifesto)
        self.assertEqual(manifesto["agentes"], [])
        self.assertEqual(manifesto["dependencias_externas"], [])
        self.assertTrue(manifesto["somente_stdlib"])
        self.assertIn("sqlite3", manifesto["imports"])
        self.assertEqual(set(manifesto["arquivos"]), set(nucleo.ARQUIVOS_BASE))
        for relativo, info in manifesto["arquivos"].items():
            caminho = RAIZ / relativo
            self.assertTrue(info["existe"], relativo)
            self.assertGreater(info["bytes"], 0, relativo)
            self.assertEqual(info["bytes"], caminho.stat().st_size, relativo)
            self.assertEqual(info["sha256"], nucleo.sha256_arquivo(caminho), relativo)
        self.assertIn("poda_legado_manifesto", manifesto["capacidades"])
        self.assertGreaterEqual(manifesto["pwa_icons"], 1)
        self.assertEqual(nucleo.verificar_base_minima(RAIZ), [])
        self.assertEqual(set(manifesto["modulos"]), set(nucleo.MODULOS_PROJETO))
        self.assertEqual(
            set(manifesto["modulos_no_disco"]), set(nucleo.MODULOS_PROJETO)
        )
        self.assertEqual(manifesto["modulos_fora_do_catalogo"], [])
        self.assertEqual(
            set(manifesto["detalhe_modulos"]), set(nucleo.MODULOS_PROJETO)
        )
        for nome, detalhe in manifesto["detalhe_modulos"].items():
            caminho = RAIZ / detalhe["arquivo"]
            self.assertTrue(detalhe["existe"], nome)
            self.assertEqual(detalhe["sha256"], nucleo.sha256_arquivo(caminho), nome)
            self.assertEqual(detalhe["dependencias_externas"], [], nome)
            self.assertTrue(detalhe["somente_stdlib"], nome)
            self.assertTrue(detalhe["teste"]["existe"], nome)
            self.assertEqual(
                detalhe["teste"]["arquivo"], f"tests/test_{nome}.py", nome
            )
            self.assertIsNotNone(detalhe["documento"], nome)
            self.assertTrue(detalhe["documento"]["existe"], nome)
            self.assertGreater(detalhe["documento"]["bytes"], 0, nome)
        integracao = manifesto["detalhe_modulos"]["integracao"]["documento"]
        self.assertEqual(integracao["arquivo"], "docs/camada1.md")
        self.assertEqual(
            integracao["sha256"],
            nucleo.sha256_arquivo(RAIZ / "docs" / "camada1.md"),
        )
        self.assertEqual(
            manifesto["documentos_por_modulo"]["integracao"], "docs/camada1.md"
        )
        self.assertEqual(
            manifesto["validade_sessao_maxima_segundos"], 24 * 3600
        )
        self.assertIn("BEGIN IMMEDIATE", manifesto["bootstrap_trava"]["mecanismo"])
        self.assertEqual(manifesto["escopos_aprovacao"], [nucleo.ESCOPO_PROMOVER])
        self.assertEqual(
            set(manifesto["acoes_sensiveis"]),
            {"criar_tenant", "listar_usuarios", "criar_usuario", "aprovar",
             "promover", "revogar", "publicar", "podar", "backup", "restore",
             "publicar_fonte", "aprovar_excecao", "executar_sandbox"},
        )

    def test_verificar_base_declara_parcial_com_arquivo_ausente(self):
        with tempfile.TemporaryDirectory() as pasta:
            problemas = nucleo.verificar_base_minima(pasta)
        self.assertTrue(problemas)
        self.assertTrue(
            any("src/nyroh_core/nucleo.py" in problema for problema in problemas)
        )
        self.assertTrue(
            any("docs/camada4-nucleo.md" in problema for problema in problemas)
        )
        manifesto = nucleo.manifesto_base(pasta)
        self.assertFalse(manifesto["arquivos"]["src/nyroh_core/nucleo.py"]["existe"])
        self.assertIsNone(manifesto["arquivos"]["src/nyroh_core/nucleo.py"]["sha256"])

    def test_tokens_css_e_pwa_icons_nao_vazio(self):
        css = nucleo.gerar_css_variables()
        self.assertIn("--nyroh-cor-primaria:", css)
        self.assertIn("--nyroh-fonte-numero-grande:", css)
        pwa = nucleo.gerar_manifesto_pwa()
        self.assertEqual(pwa["display"], "standalone")
        self.assertEqual(pwa["theme_color"], nucleo.DESIGN_TOKENS["cor"]["primaria"])
        self.assertTrue(pwa["icons"])
        icone = pwa["icons"][0]
        self.assertTrue(icone["src"].startswith("data:image/svg+xml,"))
        self.assertEqual(icone["sizes"], "any")
        self.assertEqual(icone["type"], "image/svg+xml")
        with self.assertRaises(nucleo.NucleoError):
            nucleo.gerar_manifesto_pwa(icones=[])
        with self.assertRaises(nucleo.NucleoError):
            nucleo.gerar_manifesto_pwa(icones=[{"src": "", "sizes": "any", "type": "image/svg+xml"}])
        custom = nucleo.gerar_manifesto_pwa(
            icones=[{"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]
        )
        self.assertEqual(custom["icons"][0]["src"], "/icon-512.png")

    def test_manifesto_ci_nao_autodeclara_itens_e_confere_hash(self):
        spec = importlib.util.spec_from_file_location(
            "ci_local", RAIZ / "scripts" / "ci_local.py"
        )
        ci_local = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ci_local)
        manifesto = ci_local.manifesto()
        self.assertNotIn("itens", manifesto)
        self.assertEqual(manifesto["total_arquivos"], len(manifesto["arquivos"]))
        for relativo in nucleo.ARQUIVOS_BASE:
            self.assertIn(relativo, manifesto["arquivos"])
            self.assertEqual(
                manifesto["arquivos"][relativo]["sha256"],
                nucleo.sha256_arquivo(RAIZ / relativo),
            )
        relatorio_sla = ci_local.conferir_documentos_sla()
        self.assertTrue(relatorio_sla["ok"], relatorio_sla["problemas"])
        self.assertEqual(relatorio_sla["problemas"], [])
        self.assertEqual(
            relatorio_sla["sla_suporte_minutos"]["critica"],
            {"primeira_resposta": 60, "resolucao": 480},
        )
        self.assertEqual(
            set(ci_local.modulos_do_projeto()), set(nucleo.MODULOS_PROJETO)
        )
        self.assertEqual(
            ci_local.cobertura_abaixo_do_piso({
                "ok": {"cobertura_pct": 90.0},
                "fraco": {"cobertura_pct": 10.0},
            }),
            ["fraco"],
        )
        relatorio_sondas = ci_local.sondas_nucleo()
        self.assertTrue(relatorio_sondas["ok"], relatorio_sondas["problemas"])
        self.assertTrue(all(relatorio_sondas["sondas"].values()))
        self.assertIn("listar_usuarios_owner_ok", relatorio_sondas["sondas"])
        workflow = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("scripts/ci_local.py --sondas", workflow)
        self.assertIn("scripts/ci_local.py", workflow)
        executaveis = ci_local.linhas_executaveis(
            RAIZ / "src" / "nyroh_core" / "nucleo.py"
        )
        self.assertGreater(len(executaveis), 100)

    def test_numeracao_camada4_no_documento_e_no_fonte(self):
        documento = (RAIZ / "docs" / "camada4-nucleo.md").read_text(
            encoding="utf-8"
        ).lower()
        trechos = [
            "item 14, banco e auth",
            "item 15, ci",
            "item 16, autocriacao",
            "item 17, poda",
            "item 18, nucleo",
        ]
        posicoes = [documento.index(trecho) for trecho in trechos]
        self.assertEqual(posicoes, sorted(posicoes))
        fonte = (RAIZ / "src" / "nyroh_core" / "nucleo.py").read_text(
            encoding="utf-8"
        ).lower()
        for trecho in (
            "item 14: banco e auth",
            "item 15: ci",
            "item 16: autocriacao",
            "item 17: poda",
            "item 18: nucleo",
        ):
            self.assertIn(trecho, fonte)

    def test_sem_comando_de_apagar_no_nucleo(self):
        fonte = (RAIZ / "src" / "nyroh_core" / "nucleo.py").read_text(encoding="utf-8")
        self.assertNotIn("DELETE FROM", fonte.upper())
        self.assertNotIn("DROP TABLE", fonte.upper())


if __name__ == "__main__":
    unittest.main()
