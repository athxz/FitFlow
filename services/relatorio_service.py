from datetime import datetime, time, timedelta

from repositories.assinatura_repository import AssinaturaRepository
from repositories.aula_repository import AulaRepository
from repositories.checkin_repository import CheckinRepository
from repositories.relatorio_repository import RelatorioRepository
from services.errors import ServiceError
from utils import now, parse_date, to_d_str, to_dt_str, today


def _ini(d):
    return to_dt_str(datetime.combine(d, time.min))


class RelatorioService:
    def __init__(self, conn):
        self.relatorios = RelatorioRepository(conn)
        self.checkins = CheckinRepository(conn)
        self.assinaturas = AssinaturaRepository(conn)
        self.aulas = AulaRepository(conn)

    def frequencia(self, inicio=None, fim=None):
        """RF09: check-ins por aluno no período (padrão: últimos 30 dias)."""
        fim_d = parse_date(fim) if (fim or "").strip() else today()
        ini_d = parse_date(inicio) if (inicio or "").strip() else fim_d - timedelta(days=30) if fim_d else None
        if ini_d is None or fim_d is None:
            raise ServiceError("Informe datas válidas para o período.")
        if ini_d > fim_d:
            raise ServiceError("A data inicial não pode ser maior que a data final.")
        linhas = self.relatorios.frequencia_por_aluno(_ini(ini_d), _ini(fim_d + timedelta(days=1)))
        return {"inicio": to_d_str(ini_d), "fim": to_d_str(fim_d), "linhas": linhas,
                "total": sum(l["total"] for l in linhas)}

    def resumo(self):
        hoje = today()
        return {
            "alunos_ativos": self.relatorios.alunos_ativos(),
            "assinaturas_ativas": self.assinaturas.contar_ativas(to_d_str(hoje)),
            "aulas_proximas": self.aulas.contar_proximas(to_dt_str(now())),
            "checkins_hoje": self.checkins.contar_total_no_periodo(_ini(hoje), _ini(hoje + timedelta(days=1))),
        }
