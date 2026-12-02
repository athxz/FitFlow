import unittest
from datetime import timedelta

from tests.base import AppTestCase
from database import get_conn
from repositories.aluno_repository import AlunoRepository
from repositories.assinatura_repository import AssinaturaRepository
from routes.deps import (aluno_service, aula_service, auth_service, checkin_service, plano_service,
                         relatorio_service, reserva_service)
from services.errors import ServiceError
from utils import cpf_valido, now, to_d_str, to_dt_str, today


def aluno_por_email(email):
    for a in AlunoRepository(get_conn()).listar():
        if a["email"] == email:
            return a


class TestUtils(unittest.TestCase):
    def test_cpf(self):
        self.assertTrue(cpf_valido("529.982.247-25"))
        self.assertFalse(cpf_valido("111.111.111-11"))
        self.assertFalse(cpf_valido("123.456.789-00"))


class TestAuth(AppTestCase):
    def test_login_ok_e_falha(self):
        self.assertEqual(auth_service().login("ADMIN@fitflow.com", "admin123")["perfil"], "admin")
        with self.assertRaises(ServiceError):
            auth_service().login("admin@fitflow.com", "errada")
        with self.assertRaises(ServiceError):
            auth_service().login("naoexiste@x.com", "123456")

    def test_aluno_inativo_nao_entra(self):
        a = aluno_por_email("carla@fitflow.com")
        aluno_service().alterar_status(a["id"], False)
        with self.assertRaises(ServiceError):
            auth_service().login("carla@fitflow.com", "aluno123")


class TestAlunos(AppTestCase):
    def test_cadastro_valido_e_duplicidade(self):
        svc = aluno_service()
        svc.cadastrar("Novo Aluno", "novo@x.com", "123.456.789-09",
                      "85988887777", "2000-01-01", "senha123")
        with self.assertRaises(ServiceError):  # CPF duplicado
            svc.cadastrar("Outro Nome", "outro@x.com", "123.456.789-09", "", "", "senha123")

    def test_cpf_invalido_email_duplicado_senha_curta(self):
        svc = aluno_service()
        with self.assertRaises(ServiceError):
            svc.cadastrar("Fulano Teste", "f@x.com", "111.111.111-11", "", "", "senha123")
        with self.assertRaises(ServiceError):
            svc.cadastrar("Fulano Teste", "aluno@fitflow.com", "123.456.789-09", "", "", "senha123")
        with self.assertRaises(ServiceError):
            svc.cadastrar("Fulano Teste", "f@x.com", "123.456.789-09", "", "", "123")

    def test_editar_e_inativar(self):
        a = aluno_por_email("carla@fitflow.com")
        aluno_service().editar(a["id"], "Carla M. Mendes", "carla@fitflow.com", a["cpf"], "85911112222", "")
        self.assertEqual(aluno_service().obter(a["id"])["nome"], "Carla M. Mendes")
        aluno_service().alterar_status(a["id"], False)
        self.assertEqual(aluno_service().obter(a["id"])["ativo"], 0)


class TestPlanosEPagamento(AppTestCase):
    def test_criar_plano(self):
        pid = plano_service().criar("Semestral", "499,90", "6", "Plano de 6 meses")
        self.assertGreater(pid, 0)
        with self.assertRaises(ServiceError):
            plano_service().criar("X", "10", "1")
        with self.assertRaises(ServiceError):
            plano_service().criar("Plano ok", "0", "1")
        with self.assertRaises(ServiceError):
            plano_service().criar("Plano ok", "10", "99")

    def test_contratar_aprovado(self):
        carla = aluno_por_email("carla@fitflow.com")
        r = plano_service().contratar(carla["id"], 1, "pix")
        self.assertTrue(r["aprovado"])
        self.assertIsNotNone(plano_service().assinatura_ativa(carla["id"]))
        self.assertEqual(len(self.app.extensions["fitflow_email"].enviados), 1)

    def test_pagamento_recusado_nao_ativa(self):
        carla = aluno_por_email("carla@fitflow.com")
        r = plano_service().contratar(carla["id"], 1, "cartao", "4111 1111 1111 0000")
        self.assertFalse(r["aprovado"])
        self.assertIsNone(plano_service().assinatura_ativa(carla["id"]))

    def test_cartao_invalido_e_assinatura_duplicada(self):
        carla = aluno_por_email("carla@fitflow.com")
        r = plano_service().contratar(carla["id"], 1, "cartao", "123")
        self.assertFalse(r["aprovado"])
        ana = aluno_por_email("aluno@fitflow.com")
        with self.assertRaises(ServiceError):
            plano_service().contratar(ana["id"], 1, "pix")


class TestReservas(AppTestCase):
    def _aula(self, titulo):
        return next(a for a in aula_service().listar_proximas() if a["titulo"].startswith(titulo))

    def test_reservar_e_cancelar(self):
        ana = aluno_por_email("aluno@fitflow.com")
        aula = self._aula("Yoga")
        reserva_service().reservar(ana["id"], aula["id"])
        self.assertEqual(len(reserva_service().minhas(ana["id"])), 1)
        with self.assertRaises(ServiceError):  # duplicada
            reserva_service().reservar(ana["id"], aula["id"])
        rid = reserva_service().minhas(ana["id"])[0]["id"]
        reserva_service().cancelar(rid, ana["id"])
        self.assertEqual(len(reserva_service().minhas(ana["id"])), 0)
        reserva_service().reservar(ana["id"], aula["id"])  # pode reservar de novo
        self.assertEqual(len(reserva_service().minhas(ana["id"])), 1)

    def test_sem_assinatura_negado(self):
        carla = aluno_por_email("carla@fitflow.com")
        with self.assertRaises(ServiceError) as ctx:
            reserva_service().reservar(carla["id"], self._aula("Yoga")["id"])
        self.assertIn("assinatura", str(ctx.exception))

    def test_aula_lotada(self):
        ana = aluno_por_email("aluno@fitflow.com")
        aula = self._aula("Funcional")
        self.assertTrue(aula["lotada"])
        with self.assertRaises(ServiceError) as ctx:
            reserva_service().reservar(ana["id"], aula["id"])
        self.assertIn("lotada", str(ctx.exception))

    def test_assinatura_vencida_negada(self):
        ana = aluno_por_email("aluno@fitflow.com")
        get_conn().execute("UPDATE assinatura SET fim = ? WHERE aluno_id = ?",
                           (to_d_str(today() - timedelta(days=1)), ana["id"])).close()
        get_conn().commit()
        with self.assertRaises(ServiceError):
            reserva_service().reservar(ana["id"], self._aula("Yoga")["id"])

    def test_cancelar_reserva_de_outro_aluno(self):
        bruno = aluno_por_email("bruno@fitflow.com")
        ana = aluno_por_email("aluno@fitflow.com")
        rid = reserva_service().minhas(bruno["id"])[0]["id"]
        with self.assertRaises(ServiceError):
            reserva_service().cancelar(rid, ana["id"])


class TestAulas(AppTestCase):
    def test_criar_aula(self):
        amanha = (now() + timedelta(days=2)).strftime("%Y-%m-%dT10:00")
        n = len(aula_service().listar_proximas())
        aula_service().criar("Pilates", amanha, 2, "10")
        self.assertEqual(len(aula_service().listar_proximas()), n + 1)

    def test_validacoes(self):
        futuro = (now() + timedelta(days=2)).strftime("%Y-%m-%dT10:00")
        passado = (now() - timedelta(days=2)).strftime("%Y-%m-%dT10:00")
        with self.assertRaises(ServiceError):
            aula_service().criar("Pilates", passado, 2, "10")
        with self.assertRaises(ServiceError):
            aula_service().criar("Pilates", futuro, 2, "0")
        with self.assertRaises(ServiceError):
            aula_service().criar("Pilates", futuro, 1, "10")  # usuário 1 é admin, não instrutor
        with self.assertRaises(ServiceError):
            aula_service().criar("Pilates", "lixo", 2, "10")


class TestCheckinERelatorio(AppTestCase):
    def test_checkin_ok_e_duplicado(self):
        diego = aluno_por_email("diego@fitflow.com")
        checkin_service().registrar(diego["id"])
        self.assertEqual(checkin_service().historico(diego["id"])[0]["data_hora"][:10], to_d_str(today()))
        with self.assertRaises(ServiceError):
            checkin_service().registrar(diego["id"])

    def test_checkin_sem_assinatura_negado(self):
        carla = aluno_por_email("carla@fitflow.com")
        with self.assertRaises(ServiceError) as ctx:
            checkin_service().registrar(carla["id"])
        self.assertIn("negado", str(ctx.exception))

    def test_relatorio_frequencia(self):
        dados = relatorio_service().frequencia()
        por_nome = {l["nome"]: l["total"] for l in dados["linhas"]}
        self.assertEqual(por_nome["Ana Souza"], 5)
        self.assertEqual(por_nome["Bruno Lima"], 3)
        self.assertEqual(por_nome["Carla Mendes"], 0)
        self.assertEqual(dados["total"], 9)
        d2 = relatorio_service().frequencia(to_d_str(today()), to_d_str(today()))
        self.assertEqual(d2["total"], 0)
        with self.assertRaises(ServiceError):
            relatorio_service().frequencia("2026-12-10", "2026-12-01")
        with self.assertRaises(ServiceError):
            relatorio_service().frequencia("abc", "2026-12-01")

    def test_resumo(self):
        r = relatorio_service().resumo()
        self.assertEqual(r["alunos_ativos"], 4)
        self.assertEqual(r["assinaturas_ativas"], 3)


if __name__ == "__main__":
    unittest.main()
