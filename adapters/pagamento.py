"""Adaptador de pagamento (ADR-004). O sistema depende da interface, não do fornecedor."""
from utils import only_digits

METODOS = ("cartao", "pix", "boleto")


class PagamentoGateway:
    def cobrar(self, valor, metodo, cartao=None):
        """Retorna (aprovado: bool, mensagem: str)."""
        raise NotImplementedError


class PagamentoSimulado(PagamentoGateway):
    """Gateway de teste: aprova tudo, exceto cartão inválido ou terminado em 0000."""

    def cobrar(self, valor, metodo, cartao=None):
        if metodo not in METODOS:
            return False, "Método de pagamento inválido."
        if metodo == "cartao":
            numero = only_digits(cartao)
            if len(numero) != 16:
                return False, "Número do cartão inválido (informe 16 dígitos)."
            if numero.endswith("0000"):
                return False, "Pagamento recusado pela operadora (simulado)."
        return True, "Pagamento aprovado."
