from flask import Blueprint, render_template, session, request, redirect, url_for, flash, abort
from src.core.repositories import feature_flag_repository
from src.web.helpers.maintenance_helper import get_maintenance_status
from src.core.validators.maintenance_validators import validate_maintenance_message

mantenimiento_bp = Blueprint("mantenimiento", __name__, url_prefix="/mantenimiento")

@mantenimiento_bp.route("/")
def index():
    if not session.get('SysAdmin'):
        abort(401)

    feature_flags = feature_flag_repository.get_all_feature_flags()
    # Convert to dict for template
    flags = []
    for flag in feature_flags:
        flags.append({
            'name': flag.name,
            'description': flag.description,
            'enabled': flag.enabled,
            'message': flag.message,
            'last_modified_user': flag.last_modified_user,
            'last_modified_date': flag.last_modified_date.strftime('%Y-%m-%d %H:%M:%S')
        })

    return render_template('mantenimiento/index.html', feature_flags=flags)

@mantenimiento_bp.route("/toggle/<flag_name>", methods=['POST'])
def toggle_flag(flag_name):
    if not session.get('SysAdmin'):
        abort(401)

    user_name = session.get('name', 'system_admin')
    flag, enabled_status = feature_flag_repository.toggle_feature_flag(flag_name, user_name)
    if flag:
        status = 'activado' if enabled_status else 'desactivado'
        flash(f'Modo mantenimiento {status}.', 'success')
    else:
        flash('Error al cambiar el estado del flag.', 'error')
    return redirect(url_for('mantenimiento.index'))

@mantenimiento_bp.route("/update_message", methods=['POST'])
def update_message():
    if not session.get('SysAdmin'):
        abort(401)

    message = request.form.get('maintenance_message', '')
    user_name = session.get('name', 'system_admin')

    # Validar la longitud del mensaje
    is_valid, error_msg = validate_maintenance_message(message)
    if not is_valid:
        flash(error_msg, 'error')
        return redirect(url_for('mantenimiento.index'))

    # Update the message for admin_maintenance_mode flag
    feature_flag_repository.update_feature_flag_message('admin_maintenance_mode', message, user_name)
    flash('Mensaje de mantenimiento actualizado.', 'success')
    return redirect(url_for('mantenimiento.index'))

@mantenimiento_bp.route("/update_portal_message", methods=['POST'])
def update_portal_message():
    if not session.get('SysAdmin'):
        abort(401)

    message = request.form.get('portal_maintenance_message', '')
    user_name = session.get('name', 'system_admin')

    # Validar la longitud del mensaje
    is_valid, error_msg = validate_maintenance_message(message)
    if not is_valid:
        flash(error_msg, 'error')
        return redirect(url_for('mantenimiento.index'))

    # Update the message for portal_maintenance_mode flag
    feature_flag_repository.update_feature_flag_message('portal_maintenance_mode', message, user_name)
    flash('Mensaje de mantenimiento del portal actualizado.', 'success')
    return redirect(url_for('mantenimiento.index'))




