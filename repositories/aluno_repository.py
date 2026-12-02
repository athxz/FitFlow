_BASE = ("SELECT a.id, a.usuario_id, a.cpf, a.telefone, a.data_nasc, a.ativo, u.nome, u.email "
         "FROM aluno a JOIN usuario u ON u.id = a.usuario_id")


class AlunoRepository:
    def __init__(self, conn):
        self.conn = conn

    def criar(self, usuario_id, cpf, telefone, data_nasc):
        return self.conn.insert(
            "INSERT INTO aluno (usuario_id, cpf, telefone, data_nasc, ativo) VALUES (?, ?, ?, ?, 1)",
            (usuario_id, cpf, telefone, data_nasc))

    def obter(self, aluno_id):
        return self.conn.query_one(_BASE + " WHERE a.id = ?", (aluno_id,))

    def por_usuario(self, usuario_id):
        return self.conn.query_one(_BASE + " WHERE a.usuario_id = ?", (usuario_id,))

    def por_cpf(self, cpf):
        return self.conn.query_one(_BASE + " WHERE a.cpf = ?", (cpf,))

    def listar(self, busca=""):
        if busca:
            like = "%" + busca.lower() + "%"
            return self.conn.query(
                _BASE + " WHERE LOWER(u.nome) LIKE ? OR LOWER(u.email) LIKE ? OR a.cpf LIKE ? ORDER BY u.nome",
                (like, like, like))
        return self.conn.query(_BASE + " ORDER BY u.nome")

    def listar_ativos(self):
        return self.conn.query(_BASE + " WHERE a.ativo = 1 ORDER BY u.nome")

    def atualizar(self, aluno_id, cpf, telefone, data_nasc):
        self.conn.execute("UPDATE aluno SET cpf = ?, telefone = ?, data_nasc = ? WHERE id = ?",
                          (cpf, telefone, data_nasc, aluno_id)).close()

    def definir_ativo(self, aluno_id, ativo):
        self.conn.execute("UPDATE aluno SET ativo = ? WHERE id = ?", (1 if ativo else 0, aluno_id)).close()
