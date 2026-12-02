from models.schema import RESERVA_ATIVA, RESERVA_CANCELADA
from repositories.aluno_repository import AlunoRepository
from repositories.assinatura_repository import AssinaturaRepository
from repositories.aula_repository import AulaRepository
from repositories.reserva_repository import ReservaRepository
from services.errors import ServiceError
from utils import now, to_d_str, to_dt_str, today


class ReservaService:
    def __init__(self, conn, notificacao):
        self.conn = conn
        self.reservas = ReservaRepository(conn)
        self.aulas = AulaRepository(conn)
        self.alunos = AlunoRepository(conn)
        self.assinaturas = AssinaturaRepository(conn)
        self.notificacao = notificacao

    def reservar(self, aluno_id, aula_id):
        aluno = self.alunos.obter(aluno_id)
        if not aluno or not aluno["ativo"]:
            raise ServiceError("Aluno inexistente ou inativo.")
        try:
            aula = self.aulas.obter(int(aula_id))
        except (TypeError, ValueError):
            aula = None
        if not aula:
            raise ServiceError("Aula não encontrada.")
        if aula["data_hora"] <= to_dt_str(now()):
            raise ServiceError("Esta aula já aconteceu.")
        assinatura = self.assinaturas.ativa_do_aluno(aluno_id, to_d_str(today()))
        if not assinatura:
            raise ServiceError("Reserva negada: você não possui assinatura ativa. Contrate um plano.")
        if assinatura["fim"] < aula["data_hora"][:10]:
            raise ServiceError("Reserva negada: sua assinatura vence antes da data desta aula.")
        existente = self.reservas.da_aula_e_aluno(aula["id"], aluno_id)
        if existente and existente["status"] == RESERVA_ATIVA:
            raise ServiceError("Você já reservou esta aula.")
        if self.reservas.contar_ativas(aula["id"]) >= aula["capacidade"]:
            raise ServiceError(f"Aula lotada: as {aula['capacidade']} vagas já foram preenchidas.")
        if existente:
            self.reservas.definir_status(existente["id"], RESERVA_ATIVA)
        else:
            self.reservas.criar(aula["id"], aluno_id, RESERVA_ATIVA)
        self.conn.commit()
        self.notificacao.reserva_confirmada(aluno, aula)
        return aula

    def cancelar(self, reserva_id, aluno_id):
        reserva = self.reservas.obter(reserva_id)
        if not reserva or reserva["aluno_id"] != aluno_id:
            raise ServiceError("Reserva não encontrada.")
        if reserva["status"] != RESERVA_ATIVA:
            raise ServiceError("Esta reserva já foi cancelada.")
        aula = self.aulas.obter(reserva["aula_id"])
        if aula["data_hora"] <= to_dt_str(now()):
            raise ServiceError("Não é possível cancelar uma aula que já começou.")
        self.reservas.definir_status(reserva_id, RESERVA_CANCELADA)
        self.conn.commit()
        return aula

    def minhas(self, aluno_id):
        return self.reservas.do_aluno(aluno_id, to_dt_str(now()))
