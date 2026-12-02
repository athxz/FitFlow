from models.schema import PERFIL_INSTRUTOR
from repositories.aula_repository import AulaRepository
from repositories.reserva_repository import ReservaRepository
from repositories.usuario_repository import UsuarioRepository
from services.errors import ServiceError
from utils import now, parse_dt_local, to_dt_str


class AulaService:
    def __init__(self, conn):
        self.conn = conn
        self.aulas = AulaRepository(conn)
        self.reservas = ReservaRepository(conn)
        self.usuarios = UsuarioRepository(conn)

    def criar(self, titulo, data_hora, instrutor_id, capacidade):
        titulo = (titulo or "").strip()
        if len(titulo) < 3:
            raise ServiceError("Informe o título da aula.")
        dt = parse_dt_local(data_hora)
        if dt is None:
            raise ServiceError("Informe uma data e hora válidas.")
        if dt <= now():
            raise ServiceError("A aula deve ser agendada para uma data futura.")
        try:
            cap = int(capacidade)
        except (TypeError, ValueError):
            cap = 0
        if not 1 <= cap <= 200:
            raise ServiceError("A capacidade deve ser de 1 a 200 vagas.")
        try:
            instrutor = self.usuarios.por_id(int(instrutor_id))
        except (TypeError, ValueError):
            instrutor = None
        if not instrutor or instrutor["perfil"] != PERFIL_INSTRUTOR:
            raise ServiceError("Selecione um instrutor válido.")
        aula_id = self.aulas.criar(instrutor["id"], titulo, to_dt_str(dt), cap)
        self.conn.commit()
        return aula_id

    def listar_proximas(self, aluno_id=None):
        aulas = self.aulas.listar_proximas(to_dt_str(now()))
        reservadas = self.reservas.aulas_reservadas(aluno_id) if aluno_id else set()
        for a in aulas:
            a["vagas"] = max(a["capacidade"] - a["ocupadas"], 0)
            a["lotada"] = a["ocupadas"] >= a["capacidade"]
            a["reservada"] = a["id"] in reservadas
        return aulas

    def instrutores(self):
        return self.usuarios.listar_por_perfil(PERFIL_INSTRUTOR)
