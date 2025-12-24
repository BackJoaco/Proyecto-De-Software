# Librerías estándar de Python
from datetime import datetime
from io import StringIO
import csv

# Librerías externas
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, Response
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

# Módulos internos del proyecto - Core
from src.core.repositories import (
    sites_repository,
    site_history_repository,
    user_repository,
    provinces_repository,
)
from src.core.validators.site_validators import SiteCreate, parse_form_to_input, validate_references
from src.core.utils import site_campos, site_filters, site_common_data

# Módulos internos del proyecto - Web / Handlers
from src.web.handlers.login import login_required, maintenance_required, permission_required

# Módulo imagenes
from src.core.repositories.site_image_repository import populate_image_urls,upload_images, delete_image, set_cover, reorder

#db
from src.core.database import db

bp = Blueprint("sitios", __name__, url_prefix="/sitios")

# 🟢 Listado de sitios
@bp.get("/")
@login_required
@maintenance_required()
def index():
    data = site_common_data.get_common_data()
    provinces = provinces_repository.get_provinces()
    provinces_names = [prov[1] for prov in provinces]
    cities_by_province={}
    for prov_id, prov_name in provinces:
        cities_by_province[prov_name] = provinces_repository.get_cities(prov_id)

    page = request.args.get("page", default=1, type=int)
    page = max(page, 1)
    per_page = 25

    order_by = request.args.get("order_by", "name")
    direction = request.args.get("direction", "asc")

    normalized_filters = site_filters.get_and_normalize_site_filters_and_pagination(request.args)
    sites, total_items = sites_repository.list_sites(
        text=normalized_filters["text"],
        city=normalized_filters["city"],
        province=normalized_filters["province"],
        tag_ids=normalized_filters["tag_ids"],
        conservation_state=normalized_filters["conservation_state"],
        visible=normalized_filters["visible"],
        date_from=normalized_filters["date_from"],
        date_to=normalized_filters["date_to"],
        order_by=order_by,
        direction=direction,
        page=page,
        per_page=per_page,
    )

    # Paginación
    total_pages = max((total_items + per_page - 1) // per_page, 1)

    # Si la página es mayor al total, reajustar y volver a buscar
    if page > total_pages and total_items > 0:
        page = total_pages
        sites, total_items = sites_repository.list_sites(
            text=normalized_filters["text"],
            city=normalized_filters["city"],
            province=normalized_filters["province"],
            tag_ids=normalized_filters["tag_ids"],
            conservation_state=normalized_filters["conservation_state"],
            visible=normalized_filters["visible"],
            date_from=normalized_filters["date_from"],
            date_to=normalized_filters["date_to"],
            order_by=order_by,
            direction=direction,
            page=page,
            per_page=per_page,
        )

    filters_for_template = {
        "text": normalized_filters["text"],
        "city": normalized_filters["city"],
        "province": normalized_filters["province"],
        "tags": normalized_filters["original_filters"]["tags"],
        "conservation_state": normalized_filters["original_filters"]["conservation_state"],
        "date_from": normalized_filters["date_from"].strftime("%Y-%m-%d") if normalized_filters["date_from"] else "",
        "date_to": normalized_filters["date_to"].strftime("%Y-%m-%d") if normalized_filters["date_to"] else "",
        "visible": normalized_filters["original_filters"]["visible"]
    }

    is_filtered = any(
        normalized_filters[k] not in [None, "", []]
        for k in ["text", "city", "province", "tag_ids", "conservation_state", "visible", "date_from", "date_to"]
    )


    if is_filtered:
        columns = ["name", "city", "province", "conservation_state", "visible", "actions"]
    else:
        columns = [
            "name", "short_description", "full_description", "city", "province",
            "latitude", "longitude", "category", "conservation_state",
            "inauguration_year", "registration_date", "tags", "visible", "actions"
        ]

    return render_template(
        "sitios/index.html",
        sites=sites,
        page=page,
        total_pages=total_pages,
        **data,
        order_by=order_by,
        direction=direction,
        columns=columns,
        filters=filters_for_template,
        cities_by_province=cities_by_province,
        provinces=provinces_names,
        total_items=total_items
    )



# 🟢 Mostrar formulario de creación (GET)
# No envío ciudades/provincias porque se maneja directamente con la API en el create.html
@bp.get("/create")
@permission_required("site_create")
def create_form():
    provinces = provinces_repository.get_provinces()
    provinces_names = [prov[1] for prov in provinces]
    cities_by_province = {}
    for prov_id, prov_name in provinces:
        cities_by_province[prov_name] = provinces_repository.get_cities(prov_id)
    return render_template("sitios/create.html", 
                           provinces=provinces_names, 
                           cities_by_province=cities_by_province, 
                           **site_common_data.get_common_data())


# 🟢 Procesar formulario de creación (POST)
@bp.post("/create")
@permission_required("site_create")
@login_required
@maintenance_required()
def create_site():
    try:
        payload = parse_form_to_input(request.form)
        dto = SiteCreate(**payload)
    except ValidationError as e:
        for err in e.errors():
            campo_tecnico = ".".join(map(str, err["loc"]))
            campo_amigable = site_campos.CAMPO_AMIGABLE.get(campo_tecnico, campo_tecnico)
            flash(f"El campo '{campo_amigable}' no es válido", "danger")

        provinces = provinces_repository.get_provinces()
        provinces_names = [prov[1] for prov in provinces]
        cities_by_province = {
            prov_name: provinces_repository.get_cities(prov_id)
            for prov_id, prov_name in provinces
        }

        return render_template(
            "sitios/create.html",
            provinces=provinces_names,
            cities_by_province=cities_by_province,
            form_data=request.form,
            **site_common_data.get_common_data()
        )

    ref_errs = validate_references(dto)
    if ref_errs:
        for k, v in ref_errs.items():
            flash(f"{k}: {v}", "danger")
        return redirect(url_for("sitios.index"))

    try:
        # Crear el sitio
        new_site = sites_repository.create_site(
            name=dto.name,
            short_description=dto.short_description,
            full_description=dto.full_description,
            city=dto.city,
            province=dto.province,
            latitude=dto.latitude,
            longitude=dto.longitude,
            category_id=dto.category_id,
            conservation_state_id=dto.conservation_state_id,
            inauguration_year=dto.inauguration_year,
            visible=dto.visible,
            tag_ids=dto.tag_ids,
        )
    except IntegrityError:
        db.session.rollback()
        flash("El nombre ya existe. Elegí otro.", "danger")

        provinces = provinces_repository.get_provinces()
        provinces_names = [prov[1] for prov in provinces]
        cities_by_province = {
            prov_name: provinces_repository.get_cities(prov_id)
            for prov_id, prov_name in provinces
        }

        return render_template(
            "sitios/create.html",
            provinces=provinces_names,
            cities_by_province=cities_by_province,
            form_data=request.form,
            **site_common_data.get_common_data()
        )

    # 🟢 Subir imágenes si las hay
    files = request.files.getlist("images[]")
    titles = request.form.getlist("titles[]")
    descs = request.form.getlist("descs[]")

    valid_images = [img for img in files if img.filename]

    if len(valid_images) < 1:
        flash("Debés subir al menos una imagen.", "danger")
        return redirect(request.url)
    
    if files and any(f.filename for f in files):

        try:
            upload_images(
                site_id=new_site.id,
                files=files,
                titles=titles,
                descs=descs,
            )
        except Exception as e:
            flash(f"Las imágenes no pudieron subirse: {e}", "warning")

    # Registrar historial
    user_id = user_repository.get_user_by_email(session.get("email")).id
    site_history_repository.create_site_history(
        site_id=new_site.id,
        change_type_id=1,
        user_id=user_id
    )

    flash("✅ Sitio histórico creado con éxito", "success")
    return redirect(url_for("sitios.edit_site", id=new_site.id))



# 🟢 Mostrar formulario de actualización (GET)
@bp.get("/editar/<int:id>")
@permission_required("site_edit")
@login_required
@maintenance_required()
def edit_site(id):
    provinces = provinces_repository.get_provinces()
    provinces_names = [prov[1] for prov in provinces]
    cities_by_province = {}
    for prov_id, prov_name in provinces:
        cities_by_province[prov_name] = provinces_repository.get_cities(prov_id)
    site = sites_repository.get_site_by_id(id)
    if not site:
        flash("El sitio histórico no existe.", "error")
        return redirect(url_for("sitios.index"))

    populate_image_urls(site) # Obtengo las URLS de todas las imagenes de un sitio

    data = site_common_data.get_common_data() # categories, conservation_states, tags

    return render_template(
        "sitios/create.html",
        provinces=provinces_names,
        cities_by_province=cities_by_province,
        site=site,  # objeto a editar
        **data
    )

# 🟢 Procesar formulario de actualización (POST)
@bp.post("/actualizar/<int:id>")
@permission_required("site_edit")
@login_required
@maintenance_required()
def update_site(id):
    # 1) Traer el sitio actual
    site = sites_repository.get_site_by_id(id)
    if not site:
        flash("El sitio histórico no existe.", "danger")
        return redirect(url_for("sitios.index"))

    # 2) Validar datos de entrada con Pydantic
    try:
        payload = parse_form_to_input(request.form)
        dto = SiteCreate(**payload)
    except ValidationError as e:
        for err in e.errors():
            campo_tecnico = ".".join(map(str, err["loc"]))
            campo_amigable = site_campos.CAMPO_AMIGABLE.get(campo_tecnico, campo_tecnico)
            flash(f"El campo '{campo_amigable}' no es válido", "danger")
        return redirect(url_for("sitios.edit_site", id=id))

    # 3) Validar FKs / referencias
    ref_errs = validate_references(dto)
    if ref_errs:
        for k, v in ref_errs.items():
            flash(f"{k}: {v}", "danger")
        return redirect(url_for("sitios.edit_site", id=id))

    # 🟢 4) Manejar subida de imágenes (antes de verificar cambios)
    files = request.files.getlist("images[]")
    titles = request.form.getlist("titles[]")
    descs = request.form.getlist("descs[]")

    images_uploaded = False
    
    # sirve para garantizar que las listas titles y descs tengan la misma longitud que files
    # incluso si el usuario no completó todos los títulos o descripciones en el formulario
    if files and any(f.filename for f in files):
        while len(titles) < len(files):
            titles.append("")
        while len(descs) < len(files):
            descs.append("")

        try:
            uploaded, skipped=  upload_images(site_id=id, files=files, titles=titles, descs=descs)
            if uploaded:
                flash(f"📸 {len(uploaded)} imágenes subidas correctamente.", "success")
            if skipped:
                flash(f"⚠️ Algunas imágenes no se subieron: {', '.join(skipped)}", "warning")
            images_uploaded = True
        except Exception as e:
            flash(f"Las imágenes no pudieron subirse: {e}", "warning")
            
    
    existing_images = site.images 
    valid_new = [f for f in files if f.filename]

    total_after = len(existing_images) + len(valid_new)

    if total_after < 1:
        flash("El sitio debe tener al menos una imagen.", "danger")
        return redirect(url_for("sitios.edit_site", id=id))

    # 5) Detectar cambios
    old_tags = {t.id for t in site.tags}
    new_tags = set(dto.tag_ids)
    changes_detected = []

    if site.conservation_state_id != dto.conservation_state_id:
        changes_detected.append(4)  # cambio de estado
    if site.category_id != dto.category_id:
        changes_detected.append(6)  # cambio de categoría
    if old_tags != new_tags:
        changes_detected.append(5)  # cambio de tags

    if (
        site.name != dto.name or
        site.short_description != dto.short_description or
        site.full_description != dto.full_description or
        site.city != dto.city or
        site.province != dto.province or
        site.latitude != dto.latitude or
        site.longitude != dto.longitude or
        site.inauguration_year != dto.inauguration_year or
        site.visible != dto.visible
    ):
        changes_detected.append(2)  # actualización general

    if not changes_detected and not images_uploaded:
        flash("No se detectaron cambios en el sitio histórico.", "info")
        return redirect(url_for("sitios.edit_site", id=id))

    # 6) Actualizar datos del sitio
    try:
        updated = sites_repository.update_site(
            site_id=id,
            name=dto.name,
            short_description=dto.short_description,
            full_description=dto.full_description,
            category_id=dto.category_id,
            conservation_state_id=dto.conservation_state_id,
            city=dto.city,
            province=dto.province,
            latitude=dto.latitude,
            longitude=dto.longitude,
            inauguration_year=dto.inauguration_year,
            visible=dto.visible,
            tag_ids=dto.tag_ids,
        )
        flash("✅ Sitio histórico actualizado correctamente.", "success")
    except IntegrityError:
        flash("El nombre ya existe. Elegí otro.", "danger")
        return redirect(url_for("sitios.edit_site", id=id))

    # 7) Registrar historial (solo si hubo cambios reales)
    if updated or images_uploaded:
        user_id = user_repository.get_user_by_email(session.get("email")).id
        for change_type_id in (changes_detected or [2]):
            site_history_repository.create_site_history(
                site_id=id,
                user_id=user_id,
                change_type_id=change_type_id
            )

    return redirect(url_for("sitios.edit_site", id=id))



@bp.post("/eliminar/<int:id>")
@permission_required("site_delete")
@login_required
@maintenance_required()
def delete_site(id):
    success = sites_repository.delete_site(id)
    if success:
        user_id=user_repository.get_user_by_email(session.get("email")).id
        site_history_repository.create_site_history(
            site_id=id,
            user_id=user_id,
            change_type_id=3
        )
        flash("Sitio histórico eliminado correctamente.", "success")
    else:
        flash("No se encontró el sitio histórico.", "error")
    return redirect(url_for("sitios.index"))


# 🟢 Procesar exportación de sitios (POST)
@bp.post("/exportar")
@permission_required("site_export")
def exportar_sitios():

    # 1) Normalizar filtros del POST
    normalized_filters = site_filters.get_and_normalize_site_filters_and_pagination(request.form)
    order_by = request.form.get("order_by", "name")
    direction = request.form.get("direction", "asc")

    # 2) Traer TODOS los sitios (sin paginación real)
    sitios, _total = sites_repository.list_sites(
        text=normalized_filters["text"],
        city=normalized_filters["city"],
        province=normalized_filters["province"],
        tag_ids=normalized_filters["tag_ids"],
        conservation_state=normalized_filters["conservation_state"],
        visible=normalized_filters["visible"],
        date_from=normalized_filters["date_from"],
        date_to=normalized_filters["date_to"],
        order_by=order_by,
        direction=direction,
        page=1,
        per_page=999_999  # número grande para exportar todo
    )

    # 3) Si no hay sitios, avisar y volver
    if not sitios:
        flash("No hay sitios históricos para exportar.", "danger")
        return redirect(url_for("sitios.index"))

    # 4) Campos del CSV
    fieldnames = [
        "id",
        "nombre",
        "descripcion_breve",
        "ciudad",
        "provincia",
        "estado_conservacion",
        "fecha_registro",
        "tags",
        "location",
    ]

    # 5) Armar CSV
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    for s in sitios:
        writer.writerow({
            "id": s.id,
            "nombre": s.name or "",
            "descripcion_breve": s.short_description or "",
            "ciudad": s.city or "",
            "provincia": s.province or "",
            "estado_conservacion": getattr(getattr(s, "conservation_state", None), "name", ""),
            "fecha_registro": s.registration_date.strftime("%Y-%m-%d") if s.registration_date else "",
            "tags": ", ".join([t.name for t in s.tags]) if s.tags else "",
            "location": f"POINT({s.longitude} {s.latitude})" if s.latitude and s.longitude else "",
        })

    # 6) BOM para Excel + respuesta
    csv_content = "\ufeff" + output.getvalue()
    fecha_actual = datetime.now().strftime("%Y-%m-%d_%H-%M")

    flash("Sitios históricos exportados correctamente.", "success")
    return Response(
        csv_content,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=sitios_{fecha_actual}.csv"},
    )

@bp.post("/<int:site_id>/imagenes/eliminar")
@permission_required("site_edit")
@login_required
@maintenance_required()
def eliminar_imagen(site_id):
    image_id = int(request.form["image_id"])

    # 🟢 Validación: no permitir borrar la última imagen
    site = sites_repository.get_site_by_id(site_id)
    if not site:
        flash("El sitio no existe.", "danger")
        return redirect(url_for("sitios.index"))

    if len(site.images) <= 1:
        flash("El sitio debe tener al menos una imagen. No podés eliminar la última.", "danger")
        return redirect(url_for("sitios.edit_site", id=site_id))

    try:
        ok = delete_image(site_id, image_id)
        flash("Imagen eliminada." if ok else "Imagen no encontrada.", "success" if ok else "danger")
    except Exception as e:
        flash(f"No se pudo eliminar la imagen: {e}", "danger")

    return redirect(url_for("sitios.edit_site", id=site_id))

@bp.post("/<int:site_id>/imagenes/portada")
@permission_required("site_edit")
@login_required
@maintenance_required()
def marcar_portada(site_id):
    image_id = int(request.form["image_id"])
    try:
        set_cover(site_id, image_id)
        flash("Portada actualizada.", "success")
    except Exception as e:
        flash(f"No se pudo actualizar la portada: {e}", "danger")
    return redirect(url_for("sitios.edit_site", id=site_id))

@bp.post("/<int:site_id>/imagenes/orden")
@permission_required("site_edit")
@login_required
@maintenance_required()
def ordenar_imagenes(site_id):
    ordered = [int(x) for x in request.form.getlist("ordered_ids[]")]
    reorder(site_id, ordered)
    return ("", 204)