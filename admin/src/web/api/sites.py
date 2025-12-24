from flask import Blueprint, jsonify, request, Response
from flask_jwt_extended import get_jwt_identity, jwt_required # type: ignore

from src.core.repositories import sites_repository
from src.core.validators.api_validators import validate_params, validate_ids

from src.web.handlers.response_handlers import handle_not_found, handle_unauthorized, handle_validation_error, safe_handler
from src.web.schemas.site import SiteListSchema, SiteSchema
from src.web.schemas.site import SiteListSchema, SiteSchema

import json

bp = Blueprint("sites_api", __name__, url_prefix="/api")

@bp.get("/sites/")
@safe_handler
@jwt_required(optional=True)
def index():
    params = request.args.to_dict()
    clean, errors = validate_params(params)
    if errors:
        return handle_validation_error(errors, "Parameter validation failed")

    if clean.get("favorites_only") is True:
        user_id = get_jwt_identity()
        try:
            clean["user_id"] = int(user_id) if user_id else None
        except Exception:
            return handle_unauthorized("Invalid user identity")

    sites = sites_repository.list_sites_api(**clean)
    response_schema = SiteListSchema()
    data = response_schema.dump({
        "data": sites["items"],
        "meta": {
            "page": sites["page"],
            "per_page": sites["per_page"],
            "total": sites["total"],
        }
    })
    return Response(json.dumps(data, ensure_ascii=False), mimetype='application/json'), 200

@bp.get("/sites/<site_id>")
@safe_handler
def get_site(site_id):
    ids = {"site_id": site_id}
    clean_ids, errors_ids = validate_ids(ids, ["site_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    site = sites_repository.get_site_by_id(clean_ids["site_id"])
    if not site:
        return handle_not_found("Site")
    return Response(json.dumps(SiteSchema().dump(site), ensure_ascii=False), mimetype='application/json'), 200

@bp.post("/sites/<site_id>/view")
@safe_handler
def increment_site_view(site_id):
    try:
        success = sites_repository.increment_view_count(site_id)
        if not success:
            return jsonify({
                "error": {
                    "code": "not_found",
                    "message": "Site not found"
                }
            }), 404

        return jsonify({
            "message": "View count incremented"
        }), 200
    except Exception as e:
        logging.error(f"Error inesperado en el controlador: {str(e)}", exc_info=True)
        return jsonify({
            "error": {
                "code": "error_servidor",
                "message": "Fallo el incremento de vista"
            }
        }),500