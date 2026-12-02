class CheckinRepository:
    def __init__(self, conn):
        self.conn = conn

    def criar(self, aluno_id, aula_id, data_hora):
        return self.conn.insert("INSERT INTO checkin (aluno_id, aula_id, data_hora) VALUES (?, ?, ?)",
                                (aluno_id, aula_id, data_hora))

    def contar_no_periodo(self, aluno_id, inicio, fim):
        return self.conn.query_one(
            "SELECT COUNT(*) AS total FROM checkin WHERE aluno_id = ? AND data_hora >= ? AND data_hora < ?",
            (aluno_id, inicio, fim))["total"]

    def historico(self, aluno_id, limite=15):
        return self.conn.query(
            "SELECT c.id, c.data_hora, a.titulo AS aula_titulo FROM checkin c "
            "LEFT JOIN aula a ON a.id = c.aula_id WHERE c.aluno_id = ? ORDER BY c.data_hora DESC LIMIT ?",
            (aluno_id, limite))

    def contar_total_no_periodo(self, inicio, fim):
        return self.conn.query_one(
            "SELECT COUNT(*) AS total FROM checkin WHERE data_hora >= ? AND data_hora < ?",
            (inicio, fim))["total"]
