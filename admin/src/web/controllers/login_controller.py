from flask import Blueprint
from src.web.handlers.login import handle_login, handle_logout, handle_register, login_required

login_bp = Blueprint("login", __name__)

@login_bp.route("/login", methods=['GET', 'POST'])
def login():
    return handle_login()

@login_bp.route("/registrarse", methods=['GET', 'POST'])
def registrarse():
    return handle_register()

@login_bp.route("/logout")
@login_required
def logout():
    return handle_logout()
