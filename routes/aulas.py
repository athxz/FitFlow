from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from models.schema import PERFIL_ADMIN, PERFIL_ALUNO, PERFIL_INSTRUTOR
from routes.deps import aula_service, reserva_service
from routes.security import login_required, roles_required
from services.errors import ServiceError

bp = Blueprint("aulas", __name__)


@bp.route("/aulas", methods=["GET", "POST"])
@login_required
def listar():
    svc = aula_service()
    form = {}
    if request.method == "POST":
        if g.user["perfil"] not in (PERFIL_ADMIN, PERFIL_INSTRUTOR):
            abort(403)
        form = request.form
        instrutor_id = g.user["id"] if g.user["perfil"] == PERFIL_INSTRUTOR else form.get("instrutor_id")
        try:
            svc.criar(form.get("titulo"), form.get("data_hora"), instrutor_id, form.get("capacidade"))
            flash("Aula criada com sucesso.", "success")
            return redirect(url_for("aulas.listar"))
        except ServiceError as e:
            flash(str(e), "error")
    aluno_id = g.aluno["id"] if g.user["perfil"] == PERFIL_ALUNO else None
    return render_template("aulas.html", aulas=svc.listar_proximas(aluno_id), form=form,
                           instrutores=svc.instrutores() if g.user["perfil"] == PERFIL_ADMIN else [])


@bp.route("/aulas/<int:aula_id>/reservar", methods=["POST"])
@roles_required(PERFIL_ALUNO)
def reservar(aula_id):
    try:
        aula = reserva_service().reservar(g.aluno["id"], aula_id)
        flash(f"Reserva confirmada em {aula['titulo']}!", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("aulas.listar"))


@bp.route("/reservas/<int:reserva_id>/cancelar", methods=["POST"])
@roles_required(PERFIL_ALUNO)
def cancelar(reserva_id):
    try:
        aula = reserva_service().cancelar(reserva_id, g.aluno["id"])
        flash(f"Reserva de {aula['titulo']} cancelada.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("aulas.minhas"))


@bp.route("/minhas-aulas")
@roles_required(PERFIL_ALUNO)
def minhas():
    return render_template("minhas_aulas.html", reservas=reserva_service().minhas(g.aluno["id"]))
