"""Monta os services da requisição atual (rotas nunca acessam o banco diretamente)."""
from flask import current_app

from database import get_conn
from services.aluno_service import AlunoService
from services.aula_service import AulaService
from services.auth_service import AuthService
from services.checkin_service import CheckinService
from services.notificacao_service import NotificacaoService
from services.plano_service import PlanoService
from services.relatorio_service import RelatorioService
from services.reserva_service import ReservaService


def auth_service():
    return AuthService(get_conn())


def aluno_service():
    return AlunoService(get_conn())


def notificacao_service():
    return NotificacaoService(current_app.extensions["fitflow_email"])


def plano_service():
    return PlanoService(get_conn(), current_app.extensions["fitflow_pagamento"], notificacao_service())


def aula_service():
    return AulaService(get_conn())


def reserva_service():
    return ReservaService(get_conn(), notificacao_service())


def checkin_service():
    return CheckinService(get_conn())


def relatorio_service():
    return RelatorioService(get_conn())
