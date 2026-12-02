"""FitFlow – plataforma de gestão de academia (monólito em camadas)."""
import hmac
import secrets

from flask import Flask, abort, g, render_template, request, session

import utils
from adapters.email import EmailConsole
from adapters.pagamento import PagamentoSimulado
from config import BASE_DIR, Config
from database import Database, close_conn, get_conn
from models.schema import PERFIL_ALUNO
from repositories.aluno_repository import AlunoRepository
from repositories.usuario_repository import UsuarioRepository
from seed import seed_if_empty


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    utils.set_timezone(app.config["TIMEZONE"])
    db = Database(app.config["DATABASE_URL"], BASE_DIR)
    db.init_schema()
    app.extensions["fitflow_db"] = db
    app.extensions["fitflow_pagamento"] = PagamentoSimulado()
    app.extensions["fitflow_email"] = EmailConsole()

    if app.config["AUTO_SEED"]:
        conn = db.connect()
        try:
            seed_if_empty(conn)
        finally:
            conn.close()

    app.teardown_appcontext(close_conn)

    # ---------- filtros e variáveis de template ----------
    app.add_template_filter(utils.format_money, "money")
    app.add_template_filter(utils.format_dt, "dt_br")
    app.add_template_filter(utils.format_d, "d_br")
    app.add_template_filter(utils.format_cpf, "cpf")

    def csrf_token():
        if "_csrf" not in session:
            session["_csrf"] = secrets.token_hex(16)
        return session["_csrf"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    # ---------- sessão e CSRF ----------
    @app.before_request
    def carregar_usuario():
        g.user, g.aluno = None, None
        user_id = session.get("user_id")
        if user_id:
            g.user = UsuarioRepository(get_conn()).por_id(user_id)
            if g.user is None:
                session.clear()
            elif g.user["perfil"] == PERFIL_ALUNO:
                g.aluno = AlunoRepository(get_conn()).por_usuario(g.user["id"])

    @app.before_request
    def validar_csrf():
        if app.config["CSRF_ENABLED"] and request.method == "POST":
            esperado = session.get("_csrf", "")
            recebido = request.form.get("csrf_token", "")
            if not esperado or not hmac.compare_digest(esperado, recebido):
                abort(400)

    # ---------- blueprints (camada de apresentação) ----------
    from routes import alunos, aulas, auth, checkin, main, planos, relatorios
    for module in (auth, main, alunos, planos, aulas, checkin, relatorios):
        app.register_blueprint(module.bp)

    @app.errorhandler(400)
    def erro_400(e):
        return render_template("erro.html", codigo=400, titulo="Requisição inválida",
                               msg="Sessão expirada ou formulário inválido. Volte e tente novamente."), 400

    @app.errorhandler(403)
    def erro_403(e):
        return render_template("erro.html", codigo=403, titulo="Acesso negado",
                               msg="Seu perfil não tem permissão para acessar esta página."), 403

    @app.errorhandler(404)
    def erro_404(e):
        return render_template("erro.html", codigo=404, titulo="Página não encontrada",
                               msg="O endereço informado não existe."), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
