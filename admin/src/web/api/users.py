from flask import Blueprint, Response, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required # type: ignore

from src.core.validators.review_validators import validate_review_payload
from src.core.repositories import review_repository, sites_repository, user_repository
from src.core.validators.api_validators import validate_ids, validate_pagination_params

from src.web.schemas.review import UserReviewListSchema, UserReviewSchema
from src.web.handlers.response_handlers import handle_not_found, handle_server_error, handle_validation_error, safe_handler
from src.web.schemas.site import SiteListSchema

import json

bp = Blueprint("users_api", __name__, url_prefix="/api")


@bp.get("/me/favorites")
@safe_handler
@jwt_required()
def get_my_favorites():
    user_id = get_jwt_identity()
    params = request.args.to_dict()
    clean, errors = validate_pagination_params(params)
    if errors:
        return handle_validation_error(errors, "Invalid input data")
    items, total = user_repository.get_user_favorites(user_id, **clean)
    response_schema = SiteListSchema()
    data = response_schema.dump({
        "data": items,
        "meta": {
            "page": clean['page'],
            "per_page": clean['per_page'],
            "total": total
        }
    })
    return Response(json.dumps(data, ensure_ascii=False), mimetype='application/json'), 200

@bp.put("/sites/<site_id>/favorite")
@safe_handler
@jwt_required()
def add_site_favorite(site_id):
    ids = {"site_id": site_id}
    clean_ids, errors_ids = validate_ids(ids, ["site_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    site = sites_repository.get_site_by_id(clean_ids["site_id"])
    if not site:
        return handle_not_found("Site")
    user_id = get_jwt_identity()
    user_repository.add_favorite_site(user_id, site_id)
    return jsonify({"message": "Site has been added to favorites"}), 204

@bp.delete("/sites/<site_id>/favorite")
@safe_handler
@jwt_required()
def remove_site_favorite(site_id):
    ids = {"site_id": site_id}
    clean_ids, errors_ids = validate_ids(ids, ["site_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    site = sites_repository.get_site_by_id(clean_ids["site_id"])
    if not site:
        return handle_not_found("Site")
    user_id = get_jwt_identity()
    user_repository.delete_favorite_site(user_id, site_id)
    return jsonify({"message": "Site has been removed from favorites"}), 204

@bp.get("/me/reviews")
@safe_handler
@jwt_required()
def get_my_reviews():
    user_id = get_jwt_identity()
    params = request.args.to_dict()
    order_by = params.get("order_by", "created_at")
    direction = params.get("direction", "desc")
    clean, errors = validate_pagination_params(params)
    if errors:
        return handle_validation_error(errors, "Invalid pagination parameters")
    reviews, total = review_repository.list_public_user_reviews(
        user_id, order_by=order_by, direction=direction, **clean
    )
    response_schema = UserReviewListSchema()
    data = response_schema.dump({
        "data": reviews,
        "meta": {
            "page": clean['page'],
            "per_page": clean['per_page'],
            "total": total
        }
    })
    return Response(json.dumps(data, ensure_ascii=False), mimetype='application/json'), 200

@bp.get("/me/review/<site_id>")
@safe_handler
@jwt_required()
def get_my_review_for_site(site_id):
    ids = {"site_id": site_id}
    clean_ids, errors_ids = validate_ids(ids, ["site_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "ID de sitio inválido")
    user_id = int(get_jwt_identity())
    review = review_repository.get_review_by_public_user_and_site(
        user_id, 
        clean_ids["site_id"]
    )
    if review:
        schema = UserReviewSchema()
        return jsonify(schema.dump(review)), 200
    return jsonify(None), 200

@bp.put("/me/reviews/<review_id>")
@safe_handler
@jwt_required()
def update_my_review(review_id):
    public_user_id = int(get_jwt_identity())
    ids = {"review_id": review_id}
    clean_ids, errors_ids = validate_ids(ids, ["review_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    review = review_repository.get_review_by_id(clean_ids["review_id"])
    if not review or review.public_user_id != public_user_id:
        return handle_not_found("Review")

    payload = request.get_json(silent=True) or {}

    data, errors = validate_review_payload(payload)
    if errors:
        return handle_validation_error(errors, "Los datos enviados no son válidos")

    updated = review_repository.update_review(
        clean_ids["review_id"],
        rating=data["rating"],
        content=data["comment"],
        status="pending",
        reset_rejection_reason=True,
    )

    schema = UserReviewSchema()
    return jsonify({
        "message": "La reseña fue editada y quedará pendiente de aprobación.",
        "data": schema.dump(updated)
    }), 200

@bp.delete("/me/reviews/<review_id>")
@safe_handler
@jwt_required()
def delete_my_review(review_id):
    ids = {"review_id": review_id}
    clean_ids, errors_ids = validate_ids(ids, ["review_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    user_id = int(get_jwt_identity())
    review = review_repository.get_review_by_id(clean_ids["review_id"])
    if not review or review.public_user_id != user_id:
        return handle_not_found("Review")
    ok = review_repository.delete_review(clean_ids["review_id"])
    if not ok:
        return handle_server_error(message="Failed to delete review")

    return jsonify({"message": "Reseña eliminada correctamente."}), 200