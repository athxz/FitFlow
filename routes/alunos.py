from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.schema import PERFIL_ADMIN
from routes.deps import aluno_service
from routes.security import roles_required
from services.errors import ServiceError

bp = Blueprint("alunos", __name__)


@bp.route("/alunos", methods=["GET", "POST"])
@roles_required(PERFIL_ADMIN)
def listar():
    form = {}
    if request.method == "POST":
        form = request.form
        try:
            aluno_service().cadastrar(form.get("nome"), form.get("email"), form.get("cpf"),
                                      form.get("telefone"), form.get("data_nasc"), form.get("senha"))
            flash("Aluno cadastrado com sucesso.", "success")
            return redirect(url_for("alunos.listar"))
        except ServiceError as e:
            flash(str(e), "error")
    busca = request.args.get("busca", "")
    return render_template("alunos.html", alunos=aluno_service().listar(busca), busca=busca, form=form)


@bp.route("/alunos/<int:aluno_id>/editar", methods=["GET", "POST"])
@roles_required(PERFIL_ADMIN)
def editar(aluno_id):
    svc = aluno_service()
    try:
        aluno = svc.obter(aluno_id)
    except ServiceError as e:
        flash(str(e), "error")
        return redirect(url_for("alunos.listar"))
    if request.method == "POST":
        f = request.form
        try:
            svc.editar(aluno_id, f.get("nome"), f.get("email"), f.get("cpf"), f.get("telefone"), f.get("data_nasc"))
            flash("Dados do aluno atualizados.", "success")
            return redirect(url_for("alunos.listar"))
        except ServiceError as e:
            flash(str(e), "error")
            aluno = dict(aluno, nome=f.get("nome"), email=f.get("email"), cpf=f.get("cpf"),
                         telefone=f.get("telefone"), data_nasc=f.get("data_nasc"))
    return render_template("aluno_form.html", aluno=aluno)


@bp.route("/alunos/<int:aluno_id>/status", methods=["POST"])
@roles_required(PERFIL_ADMIN)
def status(aluno_id):
    try:
        ativo = request.form.get("ativo") == "1"
        aluno_service().alterar_status(aluno_id, ativo)
        flash("Aluno ativado." if ativo else "Aluno inativado.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("alunos.listar"))
