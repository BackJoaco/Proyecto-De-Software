from flask import request, jsonify, Blueprint
from src.core.validators.user_validators import login_user, register_user
from src.core.repositories.user_repository import get_user_by_email

user_bp = Blueprint("user", __name__)

@user_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    success, message, user_info = login_user(data.get("email"), data.get("password"))
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message, "user": user_info}), 200


@user_bp.route("/register", methods=["POST"])
def register():
    data = request.json
    success, message, user_info = register_user(data)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message, "user": user_info}), 201


def get_user_by_email_func(email):
    """Obtiene un usuario por email y retorna sus datos en formato dict"""
    user = get_user_by_email(email)
    if user:
        return {
            'email': user.email,
            'name': user.alias,  # Usando alias como nombre
            'system_admin': user.system_admin
                    }
    return None
