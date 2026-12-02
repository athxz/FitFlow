from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from models.schema import PERFIL_ADMIN, PERFIL_ALUNO, PERFIL_INSTRUTOR
from routes.deps import aluno_service, checkin_service
from routes.security import roles_required
from services.errors import ServiceError

bp = Blueprint("checkin", __name__)


@bp.route("/checkin", methods=["GET", "POST"])
@roles_required(PERFIL_ALUNO, PERFIL_INSTRUTOR, PERFIL_ADMIN)
def checkin():
    eh_aluno = g.user["perfil"] == PERFIL_ALUNO
    svc = checkin_service()
    if request.method == "POST":
        aluno_id = g.aluno["id"] if eh_aluno else request.form.get("aluno_id", type=int)
        try:
            aluno = svc.registrar(aluno_id)
            flash(f"Check-in de {aluno['nome']} registrado. Bom treino!", "success")
        except ServiceError as e:
            flash(str(e), "error")
        return redirect(url_for("checkin.checkin"))
    if eh_aluno:
        return render_template("checkin.html", alunos=None, historico=svc.historico(g.aluno["id"]))
    return render_template("checkin.html", alunos=aluno_service().listar_ativos(), historico=None)
