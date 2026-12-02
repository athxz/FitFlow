import unittest

from tests.base import AppTestCase
from tests.test_services import aluno_por_email
from database import get_conn
from routes.deps import aula_service


class TestRotas(AppTestCase):
    def test_login_logout_e_protecao(self):
        r = self.client.get("/", follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])
        r = self.login("admin@fitflow.com", "errada")
        self.assertIn("E-mail ou senha inválidos", r.get_data(as_text=True))
        r = self.login("admin@fitflow.com", "admin123")
        self.assertIn("Painel do administrador", r.get_data(as_text=True))
        r = self.client.get("/logout", follow_redirects=True)
        self.assertIn("Entrar no FitFlow", r.get_data(as_text=True))

    def test_perfis_e_403(self):
        self.login("aluno@fitflow.com", "aluno123")
        self.assertEqual(self.client.get("/alunos").status_code, 403)
        self.assertEqual(self.client.get("/relatorios/frequencia").status_code, 403)
        self.assertEqual(self.client.post("/planos", data={"nome": "Hack", "valor": "1", "duracao_meses": "1"}).status_code, 403)
        self.assertEqual(self.client.post("/aulas", data={"titulo": "Hack"}).status_code, 403)

    def test_todas_as_telas_admin(self):
        self.login("admin@fitflow.com", "admin123")
        for url in ["/", "/alunos", "/alunos?busca=ana", "/alunos/1/editar", "/planos", "/assinaturas", "/aulas",
                    "/checkin", "/relatorios/frequencia", "/relatorios/frequencia?inicio=2026-01-01&fim=2026-12-31",
                    "/relatorios/frequencia?inicio=2026-12-31&fim=2026-01-01"]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)

    def test_todas_as_telas_aluno_e_instrutor(self):
        self.login("aluno@fitflow.com", "aluno123")
        for url in ["/", "/planos", "/assinaturas", "/aulas", "/minhas-aulas", "/checkin"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        c2 = self.app.test_client()
        self.login("instrutor@fitflow.com", "instrutor123", c2)
        for url in ["/", "/aulas", "/checkin"]:
            self.assertEqual(c2.get(url).status_code, 200, url)
        self.assertEqual(c2.get("/alunos").status_code, 403)
        self.assertEqual(self.client.get("/pagina-inexistente").status_code, 404)

    def test_fluxo_aluno_reserva_checkin(self):
        self.login("aluno@fitflow.com", "aluno123")
        yoga = next(a for a in aula_service().listar_proximas() if a["titulo"] == "Yoga")
        r = self.client.post(f"/aulas/{yoga['id']}/reservar", follow_redirects=True)
        self.assertIn("Reserva confirmada", r.get_data(as_text=True))
        r = self.client.get("/minhas-aulas")
        self.assertIn("Yoga", r.get_data(as_text=True))
        r = self.client.post("/checkin", follow_redirects=True)
        self.assertIn("Check-in de Ana Souza registrado", r.get_data(as_text=True))
        r = self.client.post("/checkin", follow_redirects=True)
        self.assertIn("já registrado hoje", r.get_data(as_text=True))
        funcional = next(a for a in aula_service().listar_proximas() if a["titulo"].startswith("Funcional"))
        r = self.client.post(f"/aulas/{funcional['id']}/reservar", follow_redirects=True)
        self.assertIn("Aula lotada", r.get_data(as_text=True))

    def test_fluxo_admin_cadastra_aluno_e_contrata(self):
        self.login("admin@fitflow.com", "admin123")
        r = self.client.post("/alunos", data={"nome": "Eva Nova", "email": "eva@x.com", "cpf": "123.456.789-09",
                                              "telefone": "85999998888", "data_nasc": "1999-03-04",
                                              "senha": "eva12345"}, follow_redirects=True)
        self.assertIn("Aluno cadastrado com sucesso", r.get_data(as_text=True))
        r = self.client.post("/alunos", data={"nome": "Eva Nova", "email": "eva2@x.com", "cpf": "123.456.789-09",
                                              "senha": "eva12345"}, follow_redirects=True)
        self.assertIn("CPF", r.get_data(as_text=True))
        eva = aluno_por_email("eva@x.com")
        r = self.client.post("/assinaturas", data={"aluno_id": eva["id"], "plano_id": 1, "metodo": "cartao",
                                                   "cartao": "4111111111110000"}, follow_redirects=True)
        self.assertIn("recusado", r.get_data(as_text=True))
        r = self.client.post("/assinaturas", data={"aluno_id": eva["id"], "plano_id": 1, "metodo": "pix"},
                             follow_redirects=True)
        self.assertIn("Pagamento aprovado", r.get_data(as_text=True))
        r = self.client.post(f"/alunos/{eva['id']}/status", data={"ativo": "0"}, follow_redirects=True)
        self.assertIn("Aluno inativado", r.get_data(as_text=True))
        self.client.get("/logout")
        r = self.login("eva@x.com", "eva12345")
        self.assertIn("Cadastro inativo", r.get_data(as_text=True))
        self.login("admin@fitflow.com", "admin123")
        r = self.client.post("/planos", data={"nome": "Plano Teste", "valor": "150,00", "duracao_meses": "2"},
                             follow_redirects=True)
        self.assertIn("Plano criado", r.get_data(as_text=True))
        self.assertIn("R$ 150,00", r.get_data(as_text=True))

    def test_open_redirect_bloqueado(self):
        r = self.client.post("/login?next=//evil.com", data={"email": "admin@fitflow.com", "senha": "admin123"})
        self.assertNotIn("evil.com", r.headers["Location"])


class TestCSRF(AppTestCase):
    csrf = True

    def test_post_sem_token_e_400(self):
        r = self.client.post("/login", data={"email": "admin@fitflow.com", "senha": "admin123"})
        self.assertEqual(r.status_code, 400)

    def test_post_com_token_funciona(self):
        import re
        html = self.client.get("/login").get_data(as_text=True)
        token = re.search(r'name="csrf_token" value="([0-9a-f]+)"', html).group(1)
        r = self.client.post("/login", data={"email": "admin@fitflow.com", "senha": "admin123", "csrf_token": token},
                             follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn("Painel do administrador", r.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
