from flask import Blueprint, request, render_template, redirect, url_for, flash, session
from src.web.handlers.login import login_required, admin_required, maintenance_required, permission_required
from src.core.repositories import user_repository
from src.core.repositories import role_repository
from src.core.validators.user_validators import register_user, update_user_info

user_management_controllers_bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


@user_management_controllers_bp.route("/")
@login_required
@admin_required
@maintenance_required()
@permission_required("user_view")
def index():
    """Lista usuarios con filtros, orden y paginación."""
    per_page = 25
    page = request.args.get("page", default=1, type=int)
    page = max(page, 1)

    email_query = (request.args.get("email") or "").strip()
    active_param = (request.args.get("active") or "").lower()
    active_filter = None
    if active_param == "si":
        active_filter = True
    elif active_param == "no":
        active_filter = False

    role_param = (request.args.get("role") or "").strip()
    role_filter = None
    if role_param:
        try:
            role_filter = int(role_param)
        except ValueError:
            role_filter = None

    direction = (request.args.get("direction") or "desc").lower()
    if direction not in {"asc", "desc"}:
        direction = "desc"

    users, total_items = user_repository.search_users(
        email=email_query,
        is_active=active_filter,
        role_id=role_filter,
        direction=direction,
        page=page,
        per_page=per_page,
    )

    total_pages = max((total_items + per_page - 1) // per_page, 1)
    if page > total_pages and total_items > 0:
        page = total_pages
        users, total_items = user_repository.search_users(
            email=email_query,
            is_active=active_filter,
            role_id=role_filter,
            direction=direction,
            page=page,
            per_page=per_page,
        )

    roles = role_repository.list_roles()

    return render_template(
        "usuarios/index.html",
        users=users,
        roles=roles,
        page=page,
        total_pages=total_pages,
        total_items=total_items,
        per_page=per_page,
        email=email_query,
        active=active_param,
        selected_role=str(role_filter) if role_filter is not None else "",
        direction=direction,
    )


@user_management_controllers_bp.get('/gestionar/<int:id>')
@login_required
@permission_required("user_view")
def manage(id):
    """Vista básica para gestionar un usuario identificado por id.

    Actualmente muestra los detalles principales y botones para acciones futuras.
    """
    user = user_repository.get_user_by_id(id)
    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for('usuarios.index'))
    roles = role_repository.list_roles()
    return render_template('usuarios/manage.html', 
                           user=user, 
                           roles=roles, edit_email=user.email, edit_alias=user.alias,
                           selected_role=user.role_id if user.role_id else '')



@user_management_controllers_bp.post('/eliminar/<int:id>')
@login_required
@admin_required
def delete_user(id):
    """Elimina un usuario identificado por id."""
    user = user_repository.get_user_by_id(id)
    if user.role == 'admin':
        flash('No se puede eliminar un usuario administrador.', 'error')
        return redirect(url_for('usuarios.manage', id=id))
    success = user_repository.delete_user(id)
    if success:
        flash('Usuario eliminado correctamente.', 'success')
    else:
        flash('No se encontró el usuario.', 'error')
    return redirect(url_for('usuarios.index'))


@user_management_controllers_bp.post('/toggle_enable/<int:id>')
@login_required
@admin_required
def toggle_enable(id):
    """Alterna el estado enabled de un usuario (bloquear/desbloquear)."""
    user = user_repository.get_user_by_id(id)
    if not user:
        flash('Usuario no encontrado.', 'error')
        return redirect(url_for('usuarios.index'))
    if user.role.name.lower() == 'admin':
        flash('No se puede bloquear un usuario administrador.', 'error')
        return redirect(url_for('usuarios.manage', id=id))

    user.enabled = user_repository.toggle_user_enabled(id)
    flash(('Usuario desbloqueado.' if user.enabled else 'Usuario bloqueado.'), 'success')
    return redirect(url_for('usuarios.manage', id=id))



@user_management_controllers_bp.get('/crear')
@login_required
@permission_required("user_create")
def create_form():
    """Muestra el formulario para crear un nuevo usuario."""
    roles = role_repository.list_roles()
    return render_template('usuarios/create.html', roles=roles)


@user_management_controllers_bp.post('/crear')
@login_required
@permission_required("user_create")
def create_user():
    """Procesa el formulario de creación de usuario."""
    email = request.form.get('email')
    nombre = request.form.get('nombre')
    apellido = request.form.get('apellido')
    password = request.form.get('password')
    activo = request.form.get('activo') == 'si'
    role_id = request.form.get('role_id')

    # Validaciones mínimas
    if not all([email, nombre, apellido, password, role_id]):
        flash('Todos los campos son requeridos.', 'error')
        return redirect(url_for('usuarios.create_form'))


    # Delegar validación y creación al register_user
    payload = {
        'nombre': nombre,
        'apellido': apellido,
        'email': email,
        'password': password,
        'confirm_password': request.form.get('confirm_password'),
        'role_id': role_id,
        'enabled': activo,
    }

    ok, message, user_info = register_user(payload)
    if not ok:
        flash(message, 'error')
        return redirect(url_for('usuarios.create_form'))

    flash(message, 'success')
    return redirect(url_for('usuarios.index'))


@user_management_controllers_bp.post('/actualizar/<int:id>')
@login_required
@admin_required
def update_user(id):
    user = user_repository.get_user_by_id(id)
    if not user:
        flash('Usuario no encontrado.', 'error')
        return redirect(url_for('usuarios.index'))

    payload = {
        'email': request.form.get('email'),
        'alias': request.form.get('alias'),
        'role_id': request.form.get('role_id')
    }

    ok, message, _ = update_user_info(user.id, payload)
    flash(message, 'success' if ok else 'error')

    if not ok:
        roles = role_repository.list_roles()
        form_data = {
            'email': payload.get('email'),
            'alias': payload.get('alias'),
            'role_id': payload.get('role_id')
        }
        return render_template('usuarios/manage.html',
                user=user,
                roles=roles,
                edit_email=form_data.get('email', user.email),
                edit_alias=form_data.get('alias', user.alias),
                selected_role=form_data.get('role_id', user.role_id),
                has_form_data=True), 400

    return redirect(url_for('usuarios.manage', id=user.id))

