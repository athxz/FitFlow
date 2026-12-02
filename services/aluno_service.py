from models.schema import PERFIL_ALUNO
from repositories.aluno_repository import AlunoRepository
from repositories.usuario_repository import UsuarioRepository
from services.auth_service import hash_senha
from services.errors import ServiceError
from utils import cpf_valido, email_valido, only_digits, parse_date, today


class AlunoService:
    def __init__(self, conn):
        self.conn = conn
        self.alunos = AlunoRepository(conn)
        self.usuarios = UsuarioRepository(conn)

    def _validar(self, nome, email, cpf, telefone, data_nasc, aluno_id=None, usuario_id=None):
        nome = (nome or "").strip()
        email = (email or "").strip().lower()
        cpf_num = only_digits(cpf)
        telefone = only_digits(telefone)
        if len(nome) < 3:
            raise ServiceError("Informe o nome completo do aluno.")
        if not email_valido(email):
            raise ServiceError("Informe um e-mail válido.")
        if not cpf_valido(cpf_num):
            raise ServiceError("CPF inválido.")
        if telefone and not 10 <= len(telefone) <= 11:
            raise ServiceError("Telefone inválido: informe DDD e número.")
        nasc = None
        if (data_nasc or "").strip():
            d = parse_date(data_nasc)
            if d is None or d >= today():
                raise ServiceError("Data de nascimento inválida.")
            nasc = d.strftime("%Y-%m-%d")
        outro = self.usuarios.por_email(email)
        if outro and outro["id"] != usuario_id:
            raise ServiceError("Já existe um usuário com este e-mail.")
        existente = self.alunos.por_cpf(cpf_num)
        if existente and existente["id"] != aluno_id:
            raise ServiceError("Já existe um aluno cadastrado com este CPF.")
        return nome, email, cpf_num, telefone, nasc

    def cadastrar(self, nome, email, cpf, telefone, data_nasc, senha):
        nome, email, cpf_num, telefone, nasc = self._validar(nome, email, cpf, telefone, data_nasc)
        if len(senha or "") < 6:
            raise ServiceError("A senha inicial deve ter pelo menos 6 caracteres.")
        usuario_id = self.usuarios.criar(nome, email, hash_senha(senha), PERFIL_ALUNO)
        aluno_id = self.alunos.criar(usuario_id, cpf_num, telefone, nasc)
        self.conn.commit()
        return aluno_id

    def editar(self, aluno_id, nome, email, cpf, telefone, data_nasc):
        aluno = self.obter(aluno_id)
        nome, email, cpf_num, telefone, nasc = self._validar(
            nome, email, cpf, telefone, data_nasc, aluno_id=aluno_id, usuario_id=aluno["usuario_id"])
        self.usuarios.atualizar(aluno["usuario_id"], nome, email)
        self.alunos.atualizar(aluno_id, cpf_num, telefone, nasc)
        self.conn.commit()

    def obter(self, aluno_id):
        aluno = self.alunos.obter(aluno_id)
        if not aluno:
            raise ServiceError("Aluno não encontrado.")
        return aluno

    def listar(self, busca=""):
        return self.alunos.listar((busca or "").strip())

    def listar_ativos(self):
        return self.alunos.listar_ativos()

    def alterar_status(self, aluno_id, ativo):
        self.obter(aluno_id)
        self.alunos.definir_ativo(aluno_id, ativo)
        self.conn.commit()
