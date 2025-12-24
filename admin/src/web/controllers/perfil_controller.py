from flask import Blueprint, render_template
from src.web.handlers.login import login_required, maintenance_required
from src.web.helpers.maintenance_helper import get_maintenance_status

perfil_bp = Blueprint("perfil", __name__)

@perfil_bp.route("/perfil")
@login_required
@maintenance_required()
def perfil():
    maintenance_status = get_maintenance_status()
    return render_template("perfil/index.html",
                         maintenance_active=maintenance_status['active'],
                         maintenance_message=maintenance_status['message'])
