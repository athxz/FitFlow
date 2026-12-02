from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from models.schema import PERFIL_ADMIN, PERFIL_ALUNO
from routes.deps import aluno_service, plano_service
from routes.security import login_required, roles_required
from services.errors import ServiceError

bp = Blueprint("planos", __name__)


@bp.route("/planos", methods=["GET", "POST"])
@login_required
def listar():
    form = {}
    if request.method == "POST":
        if g.user["perfil"] != PERFIL_ADMIN:
            abort(403)
        form = request.form
        try:
            plano_service().criar(form.get("nome"), form.get("valor"), form.get("duracao_meses"), form.get("descricao"))
            flash("Plano criado com sucesso.", "success")
            return redirect(url_for("planos.listar"))
        except ServiceError as e:
            flash(str(e), "error")
    return render_template("planos.html", planos=plano_service().listar(), form=form)


@bp.route("/assinaturas", methods=["GET", "POST"])
@roles_required(PERFIL_ADMIN, PERFIL_ALUNO)
def assinaturas():
    svc = plano_service()
    eh_aluno = g.user["perfil"] == PERFIL_ALUNO
    if request.method == "POST":
        aluno_id = g.aluno["id"] if eh_aluno else request.form.get("aluno_id", type=int)
        try:
            r = svc.contratar(aluno_id, request.form.get("plano_id"), request.form.get("metodo"),
                              request.form.get("cartao"))
            if r["aprovado"]:
                flash(f"{r['mensagem']} Plano {r['plano']} ativo até {r['fim'][8:]}/{r['fim'][5:7]}/{r['fim'][:4]}.", "success")
            else:
                flash(f"{r['mensagem']} A assinatura não foi ativada.", "error")
        except ServiceError as e:
            flash(str(e), "error")
        return redirect(url_for("planos.assinaturas"))
    if eh_aluno:
        return render_template("assinaturas.html", planos=svc.listar(),
                               ativa=svc.assinatura_ativa(g.aluno["id"]),
                               lista=svc.assinaturas_do_aluno(g.aluno["id"]), alunos=None)
    return render_template("assinaturas.html", planos=svc.listar(), ativa=None,
                           lista=svc.assinaturas_todas(), alunos=aluno_service().listar_ativos())
