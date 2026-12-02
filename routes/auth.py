from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from routes.deps import auth_service
from services.errors import ServiceError

bp = Blueprint("auth", __name__)


def _destino_seguro(destino):
    return destino if destino and destino.startswith("/") and not destino.startswith("//") else url_for("main.index")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            usuario = auth_service().login(request.form.get("email"), request.form.get("senha"))
        except ServiceError as e:
            flash(str(e), "error")
            return render_template("login.html")
        session.clear()
        session["user_id"] = usuario["id"]
        flash(f"Bem-vindo(a), {usuario['nome'].split()[0]}!", "success")
        return redirect(_destino_seguro(request.args.get("next")))
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("Você saiu do sistema.", "info")
    return redirect(url_for("auth.login"))
