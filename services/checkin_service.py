from datetime import datetime, time, timedelta

from repositories.aluno_repository import AlunoRepository
from repositories.assinatura_repository import AssinaturaRepository
from repositories.checkin_repository import CheckinRepository
from repositories.reserva_repository import ReservaRepository
from services.errors import ServiceError
from utils import now, to_d_str, to_dt_str, today


class CheckinService:
    def __init__(self, conn):
        self.conn = conn
        self.checkins = CheckinRepository(conn)
        self.alunos = AlunoRepository(conn)
        self.assinaturas = AssinaturaRepository(conn)
        self.reservas = ReservaRepository(conn)

    def registrar(self, aluno_id):
        aluno = self.alunos.obter(aluno_id) if aluno_id else None
        if not aluno or not aluno["ativo"]:
            raise ServiceError("Aluno inexistente ou inativo.")
        hoje = today()
        if not self.assinaturas.ativa_do_aluno(aluno["id"], to_d_str(hoje)):
            raise ServiceError("Check-in negado: assinatura vencida ou inexistente.")
        ini = to_dt_str(datetime.combine(hoje, time.min))
        fim = to_dt_str(datetime.combine(hoje + timedelta(days=1), time.min))
        if self.checkins.contar_no_periodo(aluno["id"], ini, fim) > 0:
            raise ServiceError("Check-in já registrado hoje para este aluno.")
        reserva = self.reservas.ativa_no_periodo(aluno["id"], ini, fim)
        self.checkins.criar(aluno["id"], reserva["aula_id"] if reserva else None, to_dt_str(now()))
        self.conn.commit()
        return aluno

    def historico(self, aluno_id):
        return self.checkins.historico(aluno_id)
