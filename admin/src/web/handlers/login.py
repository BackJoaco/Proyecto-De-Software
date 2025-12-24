from flask import request, session, redirect, url_for, flash, render_template, make_response, current_app, abort
import functools
from src.web.controllers import user_controllers
from src.core.repositories import feature_flag_repository , user_repository


def login_required(view_func):
    @functools.wraps(view_func)
    def wrapper(*args, **kwargs):
        if 'email' not in session:
            flash('Por favor inicia sesión para acceder a esta página', 'warning')
            return redirect(url_for('login.login'))
        return view_func(*args, **kwargs)
    return wrapper
    
def admin_required(view_func):
    @functools.wraps(view_func)
    def wrapper(*args, **kwargs):
        if  session['role_id'] != 3:
            flash('No puedes acceder a esta seccion' , 'warning')
            abort(401)
        return view_func(*args, **kwargs)
    return wrapper

def maintenance_required(is_public_route=False):
    def decorator(view_func):
        @functools.wraps(view_func)
        def wrapper(*args, **kwargs):
            admin_maintenance = feature_flag_repository.get_feature_flag_by_name('admin_maintenance_mode')
            if admin_maintenance and admin_maintenance.enabled:
                user = user_repository.get_user_by_email(session.get('email'))
                if user and (not user.system_admin):
                    return render_template(
                        'mantenimiento/portal.html',
                        maintenance_message=admin_maintenance.message)
            return view_func(*args, **kwargs)
        return wrapper
    return decorator

def permission_required(permission):
    def decorator(view_func):
        @functools.wraps(view_func)
        def wrapper(*args, **kwargs):
            user= user_repository.get_user_by_email(session.get('email'))
            if not user:
                abort(401)
            role_permissions = [p.name for p in user.role.permissions]
            if permission not in role_permissions or 'email' not in session:
                abort(401)
            return view_func(*args, **kwargs)
        return wrapper
    return decorator

def handle_login():
    admin_maintenance = feature_flag_repository.get_feature_flag_by_name('admin_maintenance_mode')
    maintenance_active = admin_maintenance.enabled if admin_maintenance else False
    maintenance_message = admin_maintenance.message if admin_maintenance and admin_maintenance.enabled else ""

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if maintenance_active:
            # Only allow system_admin to login during maintenance
            user_data = user_controllers.get_user_by_email_func(email)
            if not user_data or not user_data.get('system_admin'):
                flash(maintenance_message or "Modo mantenimiento activado. Solo administradores pueden ingresar.", 'error')
                return render_template('login/index.html', maintenance_message=maintenance_message)

        success, message, user_data = user_controllers.login_user(email, password)

        if success:
            session['email'] = user_data['email']
            session['name'] = user_data['name']
            session['role_id'] = user_data['role']
            session['SysAdmin'] = user_data['system_admin']
            return redirect(url_for('home'))

        flash(message, 'error')
        return render_template('login/index.html', maintenance_message=maintenance_message)

    return render_template('login/index.html', maintenance_message=maintenance_message)


def handle_logout():
    session.clear()
    session['just_logged_out'] = True
    flash('Has cerrado sesión exitosamente', 'info')
    return redirect(url_for('home'))


def handle_register():
    if request.method == 'POST':
        data = {
            'nombre': request.form.get('nombre'),
            'apellido': request.form.get('apellido'),
            'email': request.form.get('email'),
            'password': request.form.get('password'),
            'confirm_password': request.form.get('confirm_password')
        }

        success, message, user_data = user_controllers.register_user(data)

        if success:
            flash(message, 'success')
            return redirect(url_for('login.login'))

        flash(message, 'error')
        return render_template('registrarse/index.html')

    return render_template('registrarse/index.html')


def get_current_user():
    if 'email' in session:
        return {
            'email': session['email'],
            'name': session['name'],
            'role': session['role']
        }
    return None
