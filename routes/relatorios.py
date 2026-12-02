from flask import Blueprint, flash, render_template, request

from models.schema import PERFIL_ADMIN
from routes.deps import relatorio_service
from routes.security import roles_required
from services.errors import ServiceError

bp = Blueprint("relatorios", __name__)


@bp.route("/relatorios/frequencia")
@roles_required(PERFIL_ADMIN)
def frequencia():
    inicio, fim = request.args.get("inicio"), request.args.get("fim")
    try:
        dados = relatorio_service().frequencia(inicio, fim)
    except ServiceError as e:
        flash(str(e), "error")
        dados = relatorio_service().frequencia()
    return render_template("relatorio_frequencia.html", dados=dados)
