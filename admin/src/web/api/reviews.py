from flask import Blueprint, Response, jsonify, request

from flask_jwt_extended import get_jwt_identity, jwt_required # type: ignore

from src.core.validators.review_validators import validate_review_payload
from src.core.repositories import review_repository, sites_repository, user_repository
from src.core.validators.api_validators import validate_ids, validate_pagination_params

from src.web.handlers.response_handlers import handle_forbidden, handle_not_found, handle_server_error, handle_unauthorized, handle_validation_error, safe_handler
from src.web.schemas.review import ReviewListSchema, ReviewSchema

import json

bp = Blueprint("reviews_api", __name__, url_prefix="/api")

@bp.get("/sites/<site_id>/reviews")
@safe_handler
def get_site_reviews(site_id):
    params = request.args.to_dict()
    clean_pagination, errors_pagination = validate_pagination_params(params)
    clean_ids, errors_ids = validate_ids({"site_id": site_id}, ["site_id"])
    if errors_pagination or errors_ids:
        return handle_validation_error({**errors_pagination, **errors_ids}, "Invalid input data")
    site = sites_repository.get_site_by_id(clean_ids["site_id"])
    if not site:
        return handle_not_found("Site")
    reviews, total = review_repository.list_reviews(
        sitio_id=clean_ids["site_id"],
        order_by="created_at",
        direction="desc",
        estado="approved",
        **clean_pagination
    )
    response_schema = ReviewListSchema()
    data = response_schema.dump({
        "data": reviews,
        "meta": {
            "page": clean_pagination["page"],
            "per_page": clean_pagination["per_page"],
            "total": total,
        }
    })
    return Response(json.dumps(data, ensure_ascii=False), mimetype='application/json'), 200

    
@bp.post("/sites/<site_id>/reviews")
@safe_handler
@jwt_required()
def post_site_review(site_id):
    ids = {"site_id": site_id}
    clean_ids, errors_ids = validate_ids(ids, ["site_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    
    payload = request.get_json(silent=True) or {}

    site = sites_repository.get_site_by_id(site_id)

    if not site:
        return handle_not_found("Site")

    data, errors = validate_review_payload(payload)

    if errors:
        return handle_validation_error(errors, "Los datos enviados no son válidos")

    public_user_id = int(get_jwt_identity())

    existing_review = review_repository.get_review_by_public_user_and_site(
        public_user_id=public_user_id,
        site_id=site_id
    )
    if existing_review:
        return jsonify({
            "error": {
                "code": "review_exists",
                "message": "Ya enviaste una reseña para este sitio. Podrás editarla desde tu perfil más adelante."
            }
        }), 409
    review = review_repository.create_review(
        site_id=site_id,
        public_user_id=public_user_id,
        content=data["comment"],
        rating=data["rating"],
        status="pending"
    )

    return jsonify({
        "message": "Tu reseña fue enviada y quedará pendiente de aprobación.",
        "data": ReviewSchema().dump(review)
    }), 201

@bp.get("/sites/<site_id>/reviews/<review_id>")
@safe_handler
@jwt_required(optional=True)
def get_site_review(site_id, review_id):
    clean_ids, errors_ids = validate_ids({"site_id": site_id, "review_id": review_id}, ["site_id", "review_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    site = sites_repository.get_site_by_id(clean_ids["site_id"])
    if not site:
        return handle_not_found("Site")
    review = review_repository.get_review_by_id(clean_ids["review_id"])
    identity = get_jwt_identity()
    try:
        current_identity = int(identity) if identity else None
    except Exception:
        return handle_unauthorized("Invalid user identity")
    if review.public_user_id != current_identity and review.status != "approved":
        return handle_forbidden("You do not have permission to access this review")
    return Response(json.dumps(ReviewSchema().dump(review), ensure_ascii=False), mimetype='application/json'), 200

@bp.delete("/sites/<site_id>/reviews/<review_id>")
@safe_handler
@jwt_required()
def delete_site_review(site_id, review_id):
    ids = {"site_id": site_id, "review_id": review_id}
    clean_ids, errors_ids = validate_ids(ids, ["site_id", "review_id"])
    if errors_ids:
        return handle_validation_error(errors_ids, "Invalid input data")
    site = sites_repository.get_site_by_id(clean_ids["site_id"])
    if not site:
        return handle_not_found("Site")
    review = review_repository.get_review_by_id(review_id)
    if not review or review.site_id != clean_ids["site_id"]:
        return handle_not_found("Review")
    current_identity = int(get_jwt_identity())
    if review.public_user_id != current_identity:
        return handle_forbidden("You do not have permission to delete this review")
    success = review_repository.delete_review(review_id)
    if not success:
        return handle_server_error(message="Failed to delete the review")
    return jsonify({"message": "Review deleted successfully"}), 204