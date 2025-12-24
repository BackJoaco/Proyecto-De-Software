from flask import Blueprint, jsonify
from src.core.repositories import feature_flag_repository
from src.web.handlers.response_handlers import safe_handler

bp = Blueprint("maintenance_api", __name__, url_prefix="/api")

@bp.get("/maintenance/status")
@safe_handler
def get_maintenance_status():
    """Get the current portal maintenance mode status and message."""
    portal_maintenance = feature_flag_repository.get_feature_flag_by_name('portal_maintenance_mode')
    if portal_maintenance:
        return jsonify({
            'active': portal_maintenance.enabled,
            'message': portal_maintenance.message
        }), 200
    return jsonify({
        'active': False,
        'message': ""
    }), 200

@bp.get("/maintenance/resenas")
@safe_handler
def get_maintenance_reseñas():
    """Get current portal maintenance reseñas habilitadas"""
    reseñas_enable = feature_flag_repository.get_feature_flag_by_name('reviews_enabled')
    if reseñas_enable:
        active = reseñas_enable.enabled
        message = "La sección de reseñas está deshabilitada." if not active else ""
        return jsonify({
            'active': active,
            'message': message
        }), 200
    return jsonify({
        'active': False,
        'message': "La sección de reseñas está deshabilitada."
    }), 200