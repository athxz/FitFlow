from werkzeug.security import check_password_hash, generate_password_hash

from models.schema import PERFIL_ALUNO
from repositories.aluno_repository import AlunoRepository
from repositories.usuario_repository import UsuarioRepository
from services.errors import ServiceError


def hash_senha(senha):
    return generate_password_hash(senha, method="pbkdf2:sha256")


class AuthService:
    def __init__(self, conn):
        self.usuarios = UsuarioRepository(conn)
        self.alunos = AlunoRepository(conn)

    def login(self, email, senha):
        usuario = self.usuarios.por_email((email or "").strip().lower())
        if not usuario or not check_password_hash(usuario["senha_hash"], senha or ""):
            raise ServiceError("E-mail ou senha inválidos.")
        if usuario["perfil"] == PERFIL_ALUNO:
            aluno = self.alunos.por_usuario(usuario["id"])
            if not aluno or not aluno["ativo"]:
                raise ServiceError("Cadastro inativo. Procure a recepção da academia.")
        return usuario

    def obter_usuario(self, usuario_id):
        return self.usuarios.por_id(usuario_id)
