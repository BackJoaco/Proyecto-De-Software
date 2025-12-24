from src.core.repositories import user_repository as board
from werkzeug.security import generate_password_hash, check_password_hash
import re

def login_user(email, password):
    """Valida credenciales básicas y devuelve el resultado del intento de login."""
    if not email or not password:
        return False, "Por favor ingresa usuario y contraseña", None
    email_regex = r"^[^@]+@[^@]+\.[^@]+$"
    if not re.match(email_regex, email):
        return False, "Por favor ingresa un email válido", None
    user_data = board.get_user_by_email(email)
    if not user_data:
        return False, "Usuario y/o contraseña invalidos", None
    
    if not check_password_hash(user_data.password, password):
        return False, "Usuario y/o contraseña invalidos", None
    # Verificar que el usuario no esté bloqueado
    if not user_data.enabled:
        return False, "Usuario bloqueado. Contacta a un administrador.", None


    return True, "Login exitoso", {
        'email': user_data.email,
        'name': user_data.alias,
        'role': user_data.role_id,
        'system_admin': user_data.system_admin ,
    }


def register_user(data):
    """Registra un usuario aplicando validaciones de nombre, email, rol y contraseña."""
    nombre = data.get('nombre')
    apellido = data.get('apellido')
    email = data.get('email')
    password = data.get('password')
    confirm_password = data.get('confirm_password')
    # permitimos pasar role_id y enabled desde el payload (usado por admins)
    role_id = data.get('role_id')
    enabled = data.get('enabled', True)
    alias = f"{nombre} {apellido}"
    email_regex = r"^[^@]+@[^@]+\.[^@]+$"


    if not all([nombre, apellido, email, password, confirm_password]):
        return False, "Todos los campos son requeridos", None
    # elimino Alias ya no es requerido ser unico, se valida únicamente el email
    if password != confirm_password:
        return False, "Las contraseñas no coinciden", None
    
    user = board.get_user_by_email(email)
    if(user):
        return False, "El email ya se encuentra registrado", None

    if len(password) < 6:
        return False, "La contraseña debe tener al menos 6 caracteres", None

    if not re.match(email_regex, email):
        return False, "Por favor ingresa un email válido", None    

    if board.get_user_by_email(email) is not None:
        return False, "Este email ya está registrado", None

    hashed_password = generate_password_hash(
        password, 
        method='pbkdf2:sha256', 
        salt_length=16
    )

    # Si role_id no se proporcionó, por defecto usamos role_id=1 (public user)
    role_to_assign = int(role_id) if role_id is not None else 1

    new_user = board.create_user(
        email=email,
        alias=alias,
        password=hashed_password,
        role_id=role_to_assign,
        enabled=bool(enabled)
    )

    return True, "¡Registro exitoso! Ya puedes iniciar sesión con tu cuenta.", {
        "id": new_user.id,
        "email": new_user.email,
        "alias": new_user.alias
    }

def update_user_info(user_id, data):
    """Actualiza email, alias y rol de un usuario luego de validar el payload."""
    email = (data.get("email") or "").strip()
    alias = (data.get("alias") or "").strip()
    role_id = data.get("role_id")

    if not email or not alias or not role_id:
        return False, "Todos los campos son requeridos", None

    email_regex = r"^[^@]+@[^@]+\.[^@]+$"
    if not re.match(email_regex, email):
        return False, "Por favor ingresa un email válido", None

    existing_user = board.get_user_by_email(email)
    if existing_user and existing_user.id != user_id:
        return False, "Este email ya está registrado", None

    try:
        role_id_int = int(role_id)
    except (TypeError, ValueError):
        return False, "Rol inválido", None

    updated_user = board.update_user(
        user_id=user_id,
        email=email,
        alias=alias,
        role_id=role_id_int
    )

    if not updated_user:
        return False, "Usuario no encontrado", None

    return True, "Usuario actualizado correctamente", {
        'id': updated_user.id,
        'email': updated_user.email,
        'alias': updated_user.alias,
        'role_id': updated_user.role_id
    }
