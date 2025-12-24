from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash

from src.core.repositories import review_repository as repo
from src.core.repositories import sites_repository
from src.core.validators.review_validators import validate_reject_reason
from src.web.handlers.login import permission_required, maintenance_required


bp = Blueprint("reseñas", __name__, url_prefix="/reseñas")


@bp.get("/")
@permission_required("review_moderate")
def index():
    """Lista reseñas con filtros y orden para moderadores.

    Recupera reseñas paginadas aplicando filtros opcionales (estado, sitio,
    calificación mínima/máxima, usuario y rango de fechas) y ordenamiento por
    fecha o calificación.
    """
    per_page = 25
    page = max(request.args.get("page", default=1, type=int), 1)

    estado = request.args.get("estado")
    sitio_id = request.args.get("sitio", type=int)
    cal_min = request.args.get("cal_min", type=int)
    cal_max = request.args.get("cal_max", type=int)
    usuario = (request.args.get("usuario") or "").strip()
    raw_order_by = (request.args.get("order_by") or "created_at").lower()
    order_by = (
        raw_order_by if raw_order_by in {"created_at", "rating"} else "created_at"
    )
    raw_direction = (request.args.get("direction") or "desc").lower()
    direction = raw_direction if raw_direction in {"asc", "desc"} else "desc"

    fecha_desde = request.args.get("fecha_desde")
    fecha_hasta = request.args.get("fecha_hasta")

    def parse_date(date_str: str):
        """Convierte YYYY-MM-DD en datetime o None si el formato es inválido."""
        try:
            return datetime.strptime(date_str, "%Y-%m-%d") if date_str else None
        except ValueError:
            return None

    f_desde = parse_date(fecha_desde)
    f_hasta = parse_date(fecha_hasta)

    reviews, total_items = repo.list_reviews(
        estado=estado,
        sitio_id=sitio_id,
        cal_min=cal_min,
        cal_max=cal_max,
        fecha_desde=f_desde,
        fecha_hasta=f_hasta,
        usuario=usuario,
        order_by=order_by,
        direction=direction,
        page=page,
        per_page=per_page,
    )

    total_pages = max((total_items + per_page - 1) // per_page, 1)
    if page > total_pages and total_items > 0:
        page = total_pages
        reviews, total_items = repo.list_reviews(
            estado=estado,
            sitio_id=sitio_id,
            cal_min=cal_min,
            cal_max=cal_max,
            fecha_desde=f_desde,
            fecha_hasta=f_hasta,
            usuario=usuario,
            order_by=order_by,
            direction=direction,
            page=page,
            per_page=per_page,
        )

    # Para selector de filtros en la vista
    sites = sites_repository.list_sites()

    return render_template(
        "resenas/index.html",
        reviews=reviews,
        sites=sites,
        page=page,
        total_pages=total_pages,
        estado=estado or "",
        sitio_id=sitio_id or "",
        cal_min=cal_min or "",
        cal_max=cal_max or "",
        fecha_desde=fecha_desde or "",
        fecha_hasta=fecha_hasta or "",
        usuario=usuario,
        order_by=order_by,
        direction=direction,
        total_items=total_items,
        per_page=per_page,
    )


@bp.get("/<int:review_id>")
@permission_required("review_moderate")
def detail(review_id: int):
    """Muestra la vista de detalle para la reseña solicitada."""
    review = repo.get_review_by_id(review_id)
    if not review:
        flash("La reseña no existe.", "error")
        return redirect(url_for("reseñas.index"))
    return render_template("resenas/detail.html", review=review)


@bp.post("/<int:review_id>/approve")
@maintenance_required()
@permission_required("review_moderate")
def approve(review_id: int):
    """Aprueba una reseña pendiente e informa el resultado al moderador."""
    review = repo.set_status(review_id, "approved")
    if not review:
        flash("La reseña no existe.", "error")
    else:
        flash("Reseña aprobada.", "success")
    return redirect(request.referrer or url_for("reseñas.index"))


@bp.post("/<int:review_id>/reject")
@maintenance_required()
@permission_required("review_moderate")
def reject(review_id: int):
    """Rechaza una reseña luego de validar el motivo ingresado."""
    reason = request.form.get("reason", "")
    ok, errors = validate_reject_reason(reason)
    if not ok:
        flash(errors.get("reason") or "Motivo inválido.", "error")
        return redirect(request.referrer or url_for("reseñas.index"))

    review = repo.set_status(review_id, "rejected", rejection_reason=reason)
    if not review:
        flash("La reseña no existe.", "error")
    else:
        flash("Reseña rechazada.", "success")
    return redirect(request.referrer or url_for("reseñas.index"))


@bp.post("/<int:review_id>/delete")
@maintenance_required()
@permission_required("review_moderate")
def delete(review_id: int):
    """Elimina definitivamente una reseña tras la confirmación del moderador."""
    confirm = (request.form.get("confirm") or "").lower() == "yes"
    if not confirm:
        flash("Confirmación requerida para eliminar.", "warning")
        return redirect(url_for("reseñas.index"))
    ok = repo.delete_review(review_id)
    if ok:
        flash("Reseña eliminada.", "success")
    else:
        flash("No se pudo eliminar la reseña.", "error")
    return redirect(url_for("reseñas.index"))
