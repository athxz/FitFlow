from flask import Blueprint, g, render_template

from models.schema import PERFIL_ADMIN, PERFIL_ALUNO
from routes.deps import (aula_service, checkin_service, plano_service, relatorio_service,
                         reserva_service)
from routes.security import login_required

bp = Blueprint("main", __name__)


@bp.route("/")
@login_required
def index():
    perfil = g.user["perfil"]
    if perfil == PERFIL_ADMIN:
        return render_template("dashboard_admin.html", resumo=relatorio_service().resumo(),
                               aulas=aula_service().listar_proximas()[:5])
    if perfil == PERFIL_ALUNO:
        aluno_id = g.aluno["id"]
        return render_template("dashboard_aluno.html",
                               assinatura=plano_service().assinatura_ativa(aluno_id),
                               reservas=reserva_service().minhas(aluno_id),
                               historico=checkin_service().historico(aluno_id)[:5])
    minhas = [a for a in aula_service().listar_proximas() if a["instrutor_id"] == g.user["id"]]
    return render_template("dashboard_instrutor.html", aulas=minhas)
