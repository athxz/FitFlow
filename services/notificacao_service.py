from utils import format_d, format_dt


class NotificacaoService:
    """RF10: notificações por e-mail (via adaptador)."""

    def __init__(self, email_adapter):
        self.email = email_adapter

    def assinatura_ativada(self, aluno, plano_nome, fim):
        self.email.enviar(aluno["email"], "Sua assinatura FitFlow está ativa",
                          f"Olá, {aluno['nome']}! Seu plano {plano_nome} está ativo até {format_d(fim)}.")

    def reserva_confirmada(self, aluno, aula):
        self.email.enviar(aluno["email"], f"Reserva confirmada: {aula['titulo']}",
                          f"Olá, {aluno['nome']}! Sua vaga em {aula['titulo']} "
                          f"({format_dt(aula['data_hora'])}) está garantida.")
