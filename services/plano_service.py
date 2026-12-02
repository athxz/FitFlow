from adapters.pagamento import METODOS
from models.schema import (ASSINATURA_ATIVA, ASSINATURA_RECUSADA, PAGAMENTO_APROVADO,
                           PAGAMENTO_RECUSADO)
from repositories.aluno_repository import AlunoRepository
from repositories.assinatura_repository import AssinaturaRepository
from repositories.plano_repository import PlanoRepository
from services.errors import ServiceError
from utils import fim_assinatura, format_d, now, to_d_str, to_dt_str, today

ASSINATURA_PENDENTE = "pendente"


def _parse_valor(texto):
    s = (texto or "").replace("R$", "").strip()
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return round(float(s), 2)
    except ValueError:
        return None


class PlanoService:
    def __init__(self, conn, gateway, notificacao):
        self.conn = conn
        self.planos = PlanoRepository(conn)
        self.assinaturas = AssinaturaRepository(conn)
        self.alunos = AlunoRepository(conn)
        self.gateway = gateway
        self.notificacao = notificacao

    # --- planos (RF03) ---
    def criar(self, nome, valor, duracao_meses, descricao=""):
        nome = (nome or "").strip()
        if len(nome) < 3:
            raise ServiceError("Informe o nome do plano.")
        v = _parse_valor(valor)
        if v is None or v <= 0:
            raise ServiceError("Informe um valor maior que zero.")
        try:
            meses = int(duracao_meses)
        except (TypeError, ValueError):
            meses = 0
        if not 1 <= meses <= 36:
            raise ServiceError("A duração deve ser de 1 a 36 meses.")
        plano_id = self.planos.criar(nome, (descricao or "").strip(), v, meses)
        self.conn.commit()
        return plano_id

    def listar(self):
        return self.planos.listar()

    # --- assinaturas e pagamento (RF04) ---
    def contratar(self, aluno_id, plano_id, metodo, cartao=None):
        aluno = self.alunos.obter(aluno_id)
        if not aluno or not aluno["ativo"]:
            raise ServiceError("Aluno inexistente ou inativo.")
        try:
            plano = self.planos.obter(int(plano_id))
        except (TypeError, ValueError):
            plano = None
        if not plano:
            raise ServiceError("Selecione um plano válido.")
        if metodo not in METODOS:
            raise ServiceError("Selecione a forma de pagamento.")
        hoje = today()
        vigente = self.assinaturas.ativa_do_aluno(aluno_id, to_d_str(hoje))
        if vigente:
            raise ServiceError(f"{aluno['nome']} já possui assinatura ativa até {format_d(vigente['fim'])}.")
        inicio, fim = hoje, fim_assinatura(hoje, plano["duracao_meses"])
        assinatura_id = self.assinaturas.criar(aluno_id, plano["id"], to_d_str(inicio), to_d_str(fim),
                                               ASSINATURA_PENDENTE)
        aprovado, mensagem = self.gateway.cobrar(plano["valor"], metodo, cartao)
        self.assinaturas.criar_pagamento(assinatura_id, plano["valor"], to_dt_str(now()), metodo,
                                         PAGAMENTO_APROVADO if aprovado else PAGAMENTO_RECUSADO)
        self.assinaturas.atualizar_status(assinatura_id, ASSINATURA_ATIVA if aprovado else ASSINATURA_RECUSADA)
        self.conn.commit()
        if aprovado:
            self.notificacao.assinatura_ativada(aluno, plano["nome"], to_d_str(fim))
        return {"aprovado": aprovado, "mensagem": mensagem, "assinatura_id": assinatura_id,
                "plano": plano["nome"], "fim": to_d_str(fim)}

    def assinatura_ativa(self, aluno_id):
        return self.assinaturas.ativa_do_aluno(aluno_id, to_d_str(today()))

    def assinaturas_do_aluno(self, aluno_id):
        return self.assinaturas.listar_do_aluno(aluno_id)

    def assinaturas_todas(self):
        return self.assinaturas.listar_todas()
