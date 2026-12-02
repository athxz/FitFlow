_LISTA = ("SELECT a.id, a.titulo, a.data_hora, a.capacidade, a.instrutor_id, u.nome AS instrutor_nome, "
          "(SELECT COUNT(*) FROM reserva r WHERE r.aula_id = a.id AND r.status = 'ativa') AS ocupadas "
          "FROM aula a JOIN usuario u ON u.id = a.instrutor_id")


class AulaRepository:
    def __init__(self, conn):
        self.conn = conn

    def criar(self, instrutor_id, titulo, data_hora, capacidade):
        return self.conn.insert(
            "INSERT INTO aula (instrutor_id, titulo, data_hora, capacidade) VALUES (?, ?, ?, ?)",
            (instrutor_id, titulo, data_hora, capacidade))

    def obter(self, aula_id):
        return self.conn.query_one(_LISTA + " WHERE a.id = ?", (aula_id,))

    def listar_proximas(self, agora):
        return self.conn.query(_LISTA + " WHERE a.data_hora >= ? ORDER BY a.data_hora", (agora,))

    def contar_proximas(self, agora):
        return self.conn.query_one("SELECT COUNT(*) AS total FROM aula WHERE data_hora >= ?", (agora,))["total"]
