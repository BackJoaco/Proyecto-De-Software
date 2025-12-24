import logging
from flask import jsonify
from functools import wraps

logger = logging.getLogger(__name__)


def handle_validation_error(errors, message="Invalid input data"):
    """Handler para errores de validación"""
    return jsonify({
        "error": {
            "code": "invalid_data",
            "message": message,
            "details": errors
        }
    }), 400

def handle_not_found(resource="Resource"):
    """Handler para recurso no encontrado"""
    return jsonify({
        "error": {
            "code": "not_found",
            "message": f"{resource} not found"
        }
    }), 404

def handle_forbidden(message="You do not have permission"):
    """Handler para acceso prohibido"""
    return jsonify({
        "error": {
            "code": "forbidden",
            "message": message
        }
    }), 403

def handle_unauthorized(message="Unauthorized"):
    """Handler para no autenticado"""
    return jsonify({
        "error": {
            "code": "unauthorized",
            "message": message
        }
    }), 401

def handle_server_error(error_type="server_error", message="An unexpected error occurred"):
    """Handler para errores del servidor"""
    logger.error(f"Server error: {error_type}", exc_info=True)
    return jsonify({
        "error": {
            "code": error_type,
            "message": message
        }
    }), 500

def handle_exception(e, context=""):
    """Handler genérico para excepciones con logging"""
    error_name = type(e).__name__
    logger.error(f"Exception in {context}: {error_name}: {e}", exc_info=True)
    return handle_server_error(error_type=error_name.lower(), message="An unexpected error occurred")

def safe_handler(func):
    """Decorator para envolver endpoints con manejo de errores"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            return handle_exception(e, func.__name__)
    return wrapper
