class RelatorioRepository:
    def __init__(self, conn):
        self.conn = conn

    def frequencia_por_aluno(self, inicio, fim):
        return self.conn.query(
            "SELECT a.id, u.nome, a.cpf, a.ativo, COUNT(c.id) AS total "
            "FROM aluno a JOIN usuario u ON u.id = a.usuario_id "
            "LEFT JOIN checkin c ON c.aluno_id = a.id AND c.data_hora >= ? AND c.data_hora < ? "
            "GROUP BY a.id, u.nome, a.cpf, a.ativo ORDER BY total DESC, u.nome",
            (inicio, fim))

    def alunos_ativos(self):
        return self.conn.query_one("SELECT COUNT(*) AS total FROM aluno WHERE ativo = 1")["total"]
