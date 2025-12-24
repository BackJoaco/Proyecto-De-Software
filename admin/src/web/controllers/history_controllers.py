from flask import Blueprint, render_template, request
from src.core.repositories import site_history_repository, change_type_repository, user_repository, sites_repository
from src.web.handlers.login import permission_required
from datetime import datetime

bp = Blueprint("historial", __name__, url_prefix="/historial")

@bp.route("/<int:site_id>")
@permission_required("history_view")
def index(site_id):
    change_types= change_type_repository.list_change_types()
    page = int(request.args.get("page", 1))
    per_page = 25

    # Leer filtros del request
    filters = {
        "user_email": request.args.get("user_email"),
        "change_type_id": request.args.get("change_type_id"),
        "date_from": request.args.get("start_date"),
        "date_to": request.args.get("end_date"),
    }

    # Convertir fechas a datetime si vienen
    date_from = None
    date_to = None
    if filters["date_from"]:
        try:
            date_from = datetime.strptime(filters["date_from"], "%Y-%m-%d")
        except ValueError:
            date_from = None
    if filters["date_to"]:
        try:
            date_to = datetime.strptime(filters["date_to"], "%Y-%m-%d")
        except ValueError:
            date_to = None

    history_data = site_history_repository.list_site_histories(
        site_id=site_id,
        user_email=filters["user_email"] or None,
        change_type_id=filters["change_type_id"] or None,
        start_date=date_from,
        end_date=date_to,
        page=page,
        per_page=per_page
    )

    return render_template(
        "historial/index.html",
        history_entries=history_data["items"],
        change_types=change_types,
        page=history_data["page"],
        per_page=history_data["per_page"],
        total=history_data["total"],
        pages=history_data["pages"],
        filters=filters,
        site_id=site_id
    )

