"""Entidades do FitFlow (esquema do banco) conforme a Figura 8 do documento."""

PERFIL_ADMIN = "admin"
PERFIL_INSTRUTOR = "instrutor"
PERFIL_ALUNO = "aluno"
PERFIS = (PERFIL_ADMIN, PERFIL_INSTRUTOR, PERFIL_ALUNO)

ASSINATURA_ATIVA = "ativa"
ASSINATURA_RECUSADA = "recusada"
RESERVA_ATIVA = "ativa"
RESERVA_CANCELADA = "cancelada"
PAGAMENTO_APROVADO = "aprovado"
PAGAMENTO_RECUSADO = "recusado"

_TABLES = [
    """CREATE TABLE IF NOT EXISTS usuario (
        id {pk},
        nome TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        senha_hash TEXT NOT NULL,
        perfil TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS aluno (
        id {pk},
        usuario_id INTEGER NOT NULL UNIQUE REFERENCES usuario(id),
        cpf TEXT NOT NULL UNIQUE,
        telefone TEXT,
        data_nasc TEXT,
        ativo INTEGER NOT NULL DEFAULT 1)""",
    """CREATE TABLE IF NOT EXISTS plano (
        id {pk},
        nome TEXT NOT NULL,
        descricao TEXT,
        valor {money} NOT NULL,
        duracao_meses INTEGER NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS assinatura (
        id {pk},
        aluno_id INTEGER NOT NULL REFERENCES aluno(id),
        plano_id INTEGER NOT NULL REFERENCES plano(id),
        inicio TEXT NOT NULL,
        fim TEXT NOT NULL,
        status TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS pagamento (
        id {pk},
        assinatura_id INTEGER NOT NULL REFERENCES assinatura(id),
        valor {money} NOT NULL,
        data TEXT NOT NULL,
        metodo TEXT NOT NULL,
        status TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS aula (
        id {pk},
        instrutor_id INTEGER NOT NULL REFERENCES usuario(id),
        titulo TEXT NOT NULL,
        data_hora TEXT NOT NULL,
        capacidade INTEGER NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS reserva (
        id {pk},
        aula_id INTEGER NOT NULL REFERENCES aula(id),
        aluno_id INTEGER NOT NULL REFERENCES aluno(id),
        status TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS checkin (
        id {pk},
        aluno_id INTEGER NOT NULL REFERENCES aluno(id),
        aula_id INTEGER REFERENCES aula(id),
        data_hora TEXT NOT NULL)""",
]


def schema_statements(dialect):
    pk = "SERIAL PRIMARY KEY" if dialect == "postgres" else "INTEGER PRIMARY KEY AUTOINCREMENT"
    money = "NUMERIC(10,2)" if dialect == "postgres" else "REAL"
    return [t.format(pk=pk, money=money) for t in _TABLES]
