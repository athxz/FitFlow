class ReservaRepository:
    def __init__(self, conn):
        self.conn = conn

    def obter(self, reserva_id):
        return self.conn.query_one("SELECT * FROM reserva WHERE id = ?", (reserva_id,))

    def da_aula_e_aluno(self, aula_id, aluno_id):
        return self.conn.query_one(
            "SELECT * FROM reserva WHERE aula_id = ? AND aluno_id = ? ORDER BY id DESC LIMIT 1",
            (aula_id, aluno_id))

    def criar(self, aula_id, aluno_id, status):
        return self.conn.insert("INSERT INTO reserva (aula_id, aluno_id, status) VALUES (?, ?, ?)",
                                (aula_id, aluno_id, status))

    def definir_status(self, reserva_id, status):
        self.conn.execute("UPDATE reserva SET status = ? WHERE id = ?", (status, reserva_id)).close()

    def contar_ativas(self, aula_id):
        return self.conn.query_one(
            "SELECT COUNT(*) AS total FROM reserva WHERE aula_id = ? AND status = 'ativa'", (aula_id,))["total"]

    def aulas_reservadas(self, aluno_id):
        rows = self.conn.query("SELECT aula_id FROM reserva WHERE aluno_id = ? AND status = 'ativa'", (aluno_id,))
        return {r["aula_id"] for r in rows}

    def do_aluno(self, aluno_id, agora):
        return self.conn.query(
            "SELECT r.id, a.id AS aula_id, a.titulo, a.data_hora, u.nome AS instrutor_nome "
            "FROM reserva r JOIN aula a ON a.id = r.aula_id JOIN usuario u ON u.id = a.instrutor_id "
            "WHERE r.aluno_id = ? AND r.status = 'ativa' AND a.data_hora >= ? ORDER BY a.data_hora",
            (aluno_id, agora))

    def ativa_no_periodo(self, aluno_id, inicio, fim):
        return self.conn.query_one(
            "SELECT a.id AS aula_id FROM reserva r JOIN aula a ON a.id = r.aula_id "
            "WHERE r.aluno_id = ? AND r.status = 'ativa' AND a.data_hora >= ? AND a.data_hora < ? "
            "ORDER BY a.data_hora LIMIT 1", (aluno_id, inicio, fim))
