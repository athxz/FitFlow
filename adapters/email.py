"""Adaptador de e-mail (RF10 simulado). Troque por SMTP real implementando a mesma interface."""
import logging

log = logging.getLogger("fitflow.email")


class EmailAdapter:
    def enviar(self, destinatario, assunto, corpo):
        raise NotImplementedError


class EmailConsole(EmailAdapter):
    """Não envia e-mail de verdade: registra no log e guarda a lista em memória."""

    def __init__(self):
        self.enviados = []

    def enviar(self, destinatario, assunto, corpo):
        self.enviados.append({"para": destinatario, "assunto": assunto, "corpo": corpo})
        log.info("E-mail simulado para %s | %s", destinatario, assunto)
