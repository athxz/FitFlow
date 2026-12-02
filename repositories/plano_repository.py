class PlanoRepository:
    def __init__(self, conn):
        self.conn = conn

    def criar(self, nome, descricao, valor, duracao_meses):
        return self.conn.insert(
            "INSERT INTO plano (nome, descricao, valor, duracao_meses) VALUES (?, ?, ?, ?)",
            (nome, descricao, valor, duracao_meses))

    def listar(self):
        return self.conn.query("SELECT * FROM plano ORDER BY valor, nome")

    def obter(self, plano_id):
        return self.conn.query_one("SELECT * FROM plano WHERE id = ?", (plano_id,))

    def contar(self):
        return self.conn.query_one("SELECT COUNT(*) AS total FROM plano")["total"]
