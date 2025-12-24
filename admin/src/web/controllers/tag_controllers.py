from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.repositories import tag_repository as repo
from src.core.validators.tag_validators import validate_tag_payload
from src.web.handlers.login import  maintenance_required
from src.web.handlers.login import permission_required

tags_bp = Blueprint("tags", __name__, url_prefix="/tags")


# ------------------ Listado con búsqueda, ordenamiento y paginación ------------------
@tags_bp.route("/")
@permission_required("tag_view")
def index():
    """Muestra el listado de tags con búsqueda, orden y paginación."""
    per_page = 25
    page = request.args.get("page", default=1, type=int)
    page = max(page, 1)

    search = (request.args.get("search") or "").strip()
    raw_order_by = (request.args.get("order_by") or "name").lower()
    order_by = raw_order_by if raw_order_by in {"name", "created_at"} else "name"
    raw_direction = (request.args.get("direction") or "asc").lower()
    direction = raw_direction if raw_direction in {"asc", "desc"} else "asc"

    tags, total_items = repo.search_tags(
        name=search,
        order_by=order_by,
        direction=direction,
        page=page,
        per_page=per_page,
    )

    total_pages = max((total_items + per_page - 1) // per_page, 1)

    if page > total_pages and total_items > 0:
        page = total_pages
        tags, total_items = repo.search_tags(
            name=search,
            order_by=order_by,
            direction=direction,
            page=page,
            per_page=per_page,
        )

    return render_template(
        "tags/index.html",
        tags=tags,
        page=page,
        total_pages=total_pages,
        search=search,
        order_by=order_by,
        direction=direction,
        total_items=total_items,
        per_page=per_page,
    )


# ------------------ Crear ------------------
@tags_bp.route("/new", methods=["GET"])
@permission_required("tag_create")
def new():
    """Presenta el formulario vacío para crear un nuevo tag."""
    # Mostrar formulario de creacion
    return render_template("tags/form.html", tag=None)


@tags_bp.route("/create", methods=["POST"])
@maintenance_required()
@permission_required("tag_create")
def create():
    """Valida el formulario enviado y crea el tag cuando no hay errores."""
    # Procesar POST de creación
    is_valid, errors = validate_tag_payload(request.form)
    name = request.form.get("name", "").strip()

    if not is_valid:
        flash("Hay errores en el formulario.", "error")
        first_error = next(iter(errors.values())) if errors else "Error de validación"
        return render_template("tags/form.html", tag=None, error=first_error, name=name, field_errors=errors)

    tag = repo.create_tag(name)

    if not tag:
        flash("El nombre ya está en uso.", "error")
        return render_template("tags/form.html", tag=None, error="El nombre ya está en uso.", name=name)

    flash("Tag creado correctamente.", "success")
    return redirect(url_for("tags.index"))


# ------------------ Editar ------------------
@tags_bp.route("/edit/<int:id>", methods=["GET"])
@maintenance_required()
@permission_required("tag_edit")
def edit(id):
    """Carga el formulario de edición con los datos actuales del tag."""
    tag = repo.get_tag_by_id(id)

    if not tag:
        flash("El tag no existe.", "error")
        return redirect(url_for("tags.index"))

    return render_template("tags/form.html", tag=tag)


@tags_bp.route("/update/<int:id>", methods=["POST"])
@maintenance_required()
@permission_required("tag_edit")
def update(id):
    """Guarda el cambio de nombre del tag cuando la validación es correcta."""
    tag = repo.get_tag_by_id(id)

    if not tag:
        flash("El tag no existe.", "error")
        return redirect(url_for("tags.index"))

    is_valid, errors = validate_tag_payload(request.form)
    name = request.form.get("name", "").strip()

    if not is_valid:
        flash("Hay errores en el formulario.", "error")
        first_error = next(iter(errors.values())) if errors else "Error de validación"
        return render_template("tags/form.html", tag=tag, error=first_error, name=name, field_errors=errors)

    updated = repo.update_tag(id, name)

    if not updated:
        flash("El nombre ya está en uso. Por favor elige otro.", "error")
        return render_template("tags/form.html", tag=tag, error="El nombre ya está en uso. Por favor elige otro.", name=name)

    flash("Tag actualizado correctamente.", "success")
    return redirect(url_for("tags.index"))


# ------------------ Eliminar ------------------
@tags_bp.route("/delete/<int:id>", methods=["POST"])
@maintenance_required()
@permission_required("tag_delete")
def delete(id):
    """Elimina el tag si existe y no tiene sitios activos asociados."""
    tag = repo.get_tag_by_id(id)

    if not tag:
        flash("No se encontró el tag.", "error")
        return redirect(url_for("tags.index"))

    if repo.is_tag_in_use_by_active_site(tag.id):
        flash("No se puede eliminar ya que tiene un sitio activo ligado.", "error")
        return redirect(url_for("tags.index"))

    success = repo.delete_tag(id)
    if success:
        flash("Tag eliminado correctamente.", "success")
    else:
        flash("Hubo un error al eliminar el tag.", "error")
        
    return redirect(url_for("tags.index"))