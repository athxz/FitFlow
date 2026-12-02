class AssinaturaRepository:
    def __init__(self, conn):
        self.conn = conn

    def criar(self, aluno_id, plano_id, inicio, fim, status):
        return self.conn.insert(
            "INSERT INTO assinatura (aluno_id, plano_id, inicio, fim, status) VALUES (?, ?, ?, ?, ?)",
            (aluno_id, plano_id, inicio, fim, status))

    def atualizar_status(self, assinatura_id, status):
        self.conn.execute("UPDATE assinatura SET status = ? WHERE id = ?", (status, assinatura_id)).close()

    def ativa_do_aluno(self, aluno_id, hoje):
        return self.conn.query_one(
            "SELECT s.id, s.aluno_id, s.plano_id, s.inicio, s.fim, s.status, p.nome AS plano_nome "
            "FROM assinatura s JOIN plano p ON p.id = s.plano_id "
            "WHERE s.aluno_id = ? AND s.status = 'ativa' AND s.inicio <= ? AND s.fim >= ? "
            "ORDER BY s.fim DESC LIMIT 1", (aluno_id, hoje, hoje))

    def listar_do_aluno(self, aluno_id):
        return self.conn.query(
            "SELECT s.id, s.inicio, s.fim, s.status, p.nome AS plano_nome, p.valor AS valor "
            "FROM assinatura s JOIN plano p ON p.id = s.plano_id WHERE s.aluno_id = ? ORDER BY s.id DESC",
            (aluno_id,))

    def listar_todas(self):
        return self.conn.query(
            "SELECT s.id, s.inicio, s.fim, s.status, u.nome AS aluno_nome, p.nome AS plano_nome, p.valor AS valor "
            "FROM assinatura s JOIN plano p ON p.id = s.plano_id "
            "JOIN aluno a ON a.id = s.aluno_id JOIN usuario u ON u.id = a.usuario_id "
            "ORDER BY s.id DESC")

    def criar_pagamento(self, assinatura_id, valor, data, metodo, status):
        return self.conn.insert(
            "INSERT INTO pagamento (assinatura_id, valor, data, metodo, status) VALUES (?, ?, ?, ?, ?)",
            (assinatura_id, valor, data, metodo, status))

    def contar_ativas(self, hoje):
        return self.conn.query_one(
            "SELECT COUNT(*) AS total FROM assinatura WHERE status = 'ativa' AND inicio <= ? AND fim >= ?",
            (hoje, hoje))["total"]
