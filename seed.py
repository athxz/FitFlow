"""Dados de demonstração (criados só quando o banco está vazio)."""
from datetime import datetime, time, timedelta

from models.schema import PERFIL_ADMIN, PERFIL_ALUNO, PERFIL_INSTRUTOR
from repositories.aluno_repository import AlunoRepository
from repositories.assinatura_repository import AssinaturaRepository
from repositories.aula_repository import AulaRepository
from repositories.checkin_repository import CheckinRepository
from repositories.plano_repository import PlanoRepository
from repositories.reserva_repository import ReservaRepository
from repositories.usuario_repository import UsuarioRepository
from services.auth_service import hash_senha
from utils import fim_assinatura, now, to_d_str, to_dt_str, today


def seed_if_empty(conn):
    usuarios = UsuarioRepository(conn)
    if usuarios.contar() > 0:
        return False
    alunos, planos = AlunoRepository(conn), PlanoRepository(conn)
    assin, aulas = AssinaturaRepository(conn), AulaRepository(conn)
    reservas, checkins = ReservaRepository(conn), CheckinRepository(conn)

    usuarios.criar("Administrador FitFlow", "admin@fitflow.com", hash_senha("admin123"), PERFIL_ADMIN)
    instrutor = usuarios.criar("Marcos Treinador", "instrutor@fitflow.com", hash_senha("instrutor123"), PERFIL_INSTRUTOR)
    instrutora2 = usuarios.criar("Julia Yoga", "julia@fitflow.com", hash_senha("instrutor123"), PERFIL_INSTRUTOR)

    mensal = planos.criar("Mensal", "Acesso livre à musculação e às aulas coletivas.", 99.90, 1)
    planos.criar("Trimestral", "3 meses com desconto.", 269.90, 3)
    planos.criar("Anual", "12 meses com o melhor preço.", 899.00, 12)

    hoje = today()
    ids = {}
    for nome, email, cpf, tel, tem_plano in [
        ("Ana Souza", "aluno@fitflow.com", "52998224725", "85999990001", True),
        ("Bruno Lima", "bruno@fitflow.com", "16899535009", "85999990002", True),
        ("Carla Mendes", "carla@fitflow.com", "11144477735", "85999990003", False),
        ("Diego Alves", "diego@fitflow.com", "39053344705", "85999990004", True),
    ]:
        uid = usuarios.criar(nome, email, hash_senha("aluno123"), PERFIL_ALUNO)
        aid = alunos.criar(uid, cpf, tel, "1995-05-10")
        ids[nome] = aid
        if tem_plano:
            sid = assin.criar(aid, mensal, to_d_str(hoje - timedelta(days=5)),
                              to_d_str(fim_assinatura(hoje - timedelta(days=5), 1)), "ativa")
            assin.criar_pagamento(sid, 99.90, to_dt_str(now() - timedelta(days=5)), "pix", "aprovado")

    def aula(dias, hora, minuto, titulo, instr, cap):
        dt = datetime.combine(hoje + timedelta(days=dias), time(hora, minuto))
        return aulas.criar(instr, titulo, to_dt_str(dt), cap)

    a1 = aula(1, 7, 0, "Spinning", instrutor, 15)
    aula(1, 18, 30, "Musculação guiada", instrutor, 20)
    aula(2, 9, 0, "Yoga", instrutora2, 12)
    funcional = aula(2, 19, 0, "Funcional (turma reduzida)", instrutor, 2)
    aula(3, 6, 30, "Alongamento", instrutora2, 10)
    reservas.criar(funcional, ids["Bruno Lima"], "ativa")
    reservas.criar(funcional, ids["Diego Alves"], "ativa")
    reservas.criar(a1, ids["Bruno Lima"], "ativa")

    for nome, dias in [("Ana Souza", [1, 2, 3, 4, 5]), ("Bruno Lima", [1, 3, 5]), ("Diego Alves", [2])]:
        for d in dias:
            dt = datetime.combine(hoje - timedelta(days=d), time(18, 0))
            checkins.criar(ids[nome], None, to_dt_str(dt))
    conn.commit()
    return True
