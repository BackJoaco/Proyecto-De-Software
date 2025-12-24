def validate_review_payload(payload):
    """
    Valida el comentario y rating de una reseña.
    Devuelve (data, errors).
    data -> {"comment": str, "rating": int}
    errors -> {"campo": ["mensaje"]}
    """

    errors = {}

    raw_comment = payload.get("comment")
    comment = raw_comment.strip() if isinstance(raw_comment, str) else None

    if not comment:
        errors["comment"] = ["La reseña es obligatoria."]
    elif len(comment) < 20 or len(comment) > 1000:
        errors["comment"] = ["El texto debe tener entre 20 y 1000 caracteres."]

    raw_rating = payload.get("rating")
    rating = None

    try:
        rating = int(raw_rating)
    except (TypeError, ValueError):
        errors["rating"] = ["La puntuación debe ser un número entero."]

    if rating is not None and (rating < 1 or rating > 5):
        errors["rating"] = ["La puntuación debe estar entre 1 y 5."]

    return {"comment": comment, "rating": rating}, errors

def validate_reject_reason(reason: str) -> tuple[bool, dict[str, str]]:
    """Verifica que exista un motivo de rechazo y que no supere los 200 caracteres."""
    errors: dict[str, str] = {}
    value = (reason or "").strip()
    if not value:
        errors["reason"] = "El motivo de rechazo es obligatorio."
    elif len(value) > 200:
        errors["reason"] = "El motivo de rechazo no puede superar 200 caracteres."
    return (len(errors) == 0, errors)

