class UsuarioRepository:
    def __init__(self, conn):
        self.conn = conn

    def por_email(self, email):
        return self.conn.query_one("SELECT * FROM usuario WHERE email = ?", (email,))

    def por_id(self, usuario_id):
        return self.conn.query_one("SELECT * FROM usuario WHERE id = ?", (usuario_id,))

    def criar(self, nome, email, senha_hash, perfil):
        return self.conn.insert(
            "INSERT INTO usuario (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil))

    def atualizar(self, usuario_id, nome, email):
        self.conn.execute("UPDATE usuario SET nome = ?, email = ? WHERE id = ?",
                          (nome, email, usuario_id)).close()

    def contar(self):
        return self.conn.query_one("SELECT COUNT(*) AS total FROM usuario")["total"]

    def listar_por_perfil(self, perfil):
        return self.conn.query("SELECT id, nome, email FROM usuario WHERE perfil = ? ORDER BY nome", (perfil,))
