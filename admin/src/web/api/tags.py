from flask import Blueprint, jsonify, request
from src.core.database import db  
from src.core.models.tag import Tag
from src.web.schemas.tag import TagSchema  
from src.core.repositories import tag_repository

bp = Blueprint("tags_api", __name__, url_prefix="/api")

tag_schema = TagSchema(many=True)

@bp.get("/tags/")
def index():
    """
    Obtiene un listado completo de todos los tags.
    """
    try:
        tags = tag_repository.get_all_tags()
        serialized_data = tag_schema.dump(tags)
        response_data = {
            "data": serialized_data
        }
        return jsonify(response_data), 200
    except Exception as e: 
        logging.error(f"Error inesperado en el controlador: {str(e)}", exc_info=True)
        return jsonify({
            "error": {
                "code":"server_error",
                "message": "Fallo la conexion con el servidor"
            }
        }), 500