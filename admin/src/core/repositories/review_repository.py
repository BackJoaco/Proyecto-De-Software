from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from src.core.database import db
from src.core.models.public_user import UsuarioPublico
from src.core.models.review import Review


def create_review(
    site_id: int,
    public_user_id: int,
    rating: int,
    content: str,
    status: str = "pending",
    rejection_reason: str | None = None,
) -> Review:
    """
    Crea una resena nueva solo si el usuario publico aun no califico al sitio;
    en caso contrario devuelve la existente para mantener una por usuario publico/sitio.
    """
    existing = get_review_by_public_user_and_site(
        public_user_id=public_user_id, site_id=site_id
    )
    if existing:
        return existing

    review = Review(
        site_id=site_id,
        public_user_id=public_user_id,
        rating=rating,
        content=content,
        status=status,
        rejection_reason=rejection_reason,
    )
    db.session.add(review)
    db.session.commit()
    return review


def get_review_by_id(review_id: int) -> Optional[Review]:
    """Devuelve la resena con el ID indicado o None si no se encuentra."""
    return db.session.query(Review).filter(Review.id == review_id).first()


def delete_review(review_id: int) -> bool:
    """Elimina la resena por ID y retorna True cuando se borro."""
    review = get_review_by_id(review_id)
    if not review:
        return False
    db.session.delete(review)
    db.session.commit()
    return True


def get_review_by_public_user_and_site(
    public_user_id: int, site_id: int
) -> Optional[Review]:
    """Devuelve la resena creada por un usuario publico para un sitio o None si no existe."""
    return (
        db.session.query(Review)
        .filter(Review.public_user_id == public_user_id, Review.site_id == site_id)
        .first()
    )


def list_public_user_reviews(
    public_user_id: int,
    page: int = 1,
    per_page: int = 25,
    order_by: str = "updated_at",
    direction: str = "desc",
) -> Tuple[List[Review], int]:
    """Lista resenas pertenecientes a un usuario publico con paginacion."""
    try:
        page = int(page)
    except (TypeError, ValueError):
        page = 1
    page = max(page, 1)

    try:
        per_page = int(per_page)
    except (TypeError, ValueError):
        per_page = 25
    per_page = max(per_page, 1)

    valid_order = {
        "updated_at": Review.updated_at,
        "created_at": Review.created_at,
    }
    order_field = valid_order.get(order_by, Review.updated_at)
    if direction == "asc":
        order_clause = order_field.asc()
    else:
        order_clause = order_field.desc()

    query = (
        db.session.query(Review)
        .options(joinedload(Review.site))
        .filter(Review.public_user_id == public_user_id)
        .order_by(order_clause)
    )
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def update_review(
    review_id: int,
    *,
    rating: int,
    content: str,
    status: str | None = None,
    reset_rejection_reason: bool = False,
) -> Optional[Review]:
    """Actualiza rating, contenido y estado de una resena."""
    review = get_review_by_id(review_id)
    if not review:
        return None

    review.rating = rating
    review.content = content
    if status:
        review.status = status
    if reset_rejection_reason:
        review.rejection_reason = None

    review.updated_at = datetime.utcnow()
    db.session.commit()
    return review


def set_status(
    review_id: int, new_status: str, rejection_reason: str | None = None
) -> Optional[Review]:
    """Actualiza el estado (y la razon de rechazo opcional) y devuelve la resena modificada."""
    review = get_review_by_id(review_id)
    if not review:
        return None

    review.status = new_status
    if new_status == "rejected":
        review.rejection_reason = rejection_reason
    else:
        review.rejection_reason = None
    review.updated_at = datetime.utcnow()
    db.session.commit()
    return review


def list_reviews(
    *,
    estado: Optional[str] = None,
    sitio_id: Optional[int] = None,
    cal_min: Optional[int] = None,
    cal_max: Optional[int] = None,
    fecha_desde: Optional[datetime] = None,
    fecha_hasta: Optional[datetime] = None,
    usuario: Optional[str] = None,
    order_by: str = "created_at",
    direction: str = "desc",
    page: int = 1,
    per_page: int = 25,
) -> Tuple[List[Review], int]:
    """Obtiene resenas paginadas aplicando los filtros recibidos y el total disponible."""
    query = db.session.query(Review).join(Review.site).join(Review.public_user)

    if estado in {"pending", "approved", "rejected"}:
        query = query.filter(Review.status == estado)

    if sitio_id:
        query = query.filter(Review.site_id == sitio_id)

    if cal_min is not None:
        query = query.filter(Review.rating >= int(cal_min))

    if cal_max is not None:
        query = query.filter(Review.rating <= int(cal_max))

    if fecha_desde is not None:
        query = query.filter(Review.created_at >= fecha_desde)

    if fecha_hasta is not None:
        query = query.filter(Review.created_at <= fecha_hasta)

    if usuario:
        like = f"%{usuario.strip()}%"
        query = query.filter(
            or_(
                UsuarioPublico.email.ilike(like),
                UsuarioPublico.name.ilike(like),
            )
        )

    valid_order = {
        "created_at": Review.created_at,
        "rating": Review.rating,
    }

    order_field = valid_order.get(order_by, Review.created_at)
    if direction == "asc":
        query = query.order_by(order_field.asc())
    else:
        query = query.order_by(order_field.desc())

    total = query.count()
    if page < 1:
        page = 1
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    return items, total
