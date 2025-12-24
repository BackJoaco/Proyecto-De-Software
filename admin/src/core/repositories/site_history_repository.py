from src.core.models.site_history import SiteHistory
from src.core.database import db
from src.core.repositories import user_repository, sites_repository
from datetime import datetime


def list_site_histories(site_id, user_email=None, change_type_id=None, start_date=None, end_date=None,page=1, per_page=25):
    """
    Lista el historial de cambios de un sitio con filtros y paginación.

    Permite filtrar los cambios por usuario (vía email), tipo de cambio,
    y rango de fechas. Los resultados se ordenan desde el cambio más
    reciente al más antiguo.

    Parámetros:
        site_id (int): ID del sitio cuyo historial se desea obtener.
        user_email (str, opcional): Email del usuario que realizó el cambio.
        change_type_id (int, opcional): Tipo de cambio a filtrar.
        start_date (date, opcional): Fecha mínima del registro del cambio.
        end_date (date, opcional): Fecha máxima del registro del cambio.
        page (int): Número de página (para paginación).
        per_page (int): Cantidad de elementos por página.

    Retorna:
        dict: Diccionario con:
            - "items": Lista de objetos SiteHistory.
            - "total": Cantidad total de registros.
            - "page": Página actual.
            - "per_page": Cantidad de registros por página.
            - "pages": Total de páginas disponibles.
    """
    
    query = db.session.query(SiteHistory)
    query = query.filter_by(site_id=site_id)
    if user_email is not None:
        user = user_repository.get_user_by_email(user_email)
        if user:
            user_id = user.id 
        else: user_id = None
        query = query.filter_by(user_id=user_id)
    if change_type_id is not None:
        query = query.filter_by(change_type_id=change_type_id)
    if start_date is not None:
        query = query.filter(SiteHistory.changed_at >= start_date)
    if end_date is not None:
        query = query.filter(SiteHistory.changed_at <= end_date)

    query=query.order_by(SiteHistory.changed_at.desc())
    total=query.count()
    results=query.offset((page - 1) * per_page).limit(per_page).all()
    
    return{
        "items": results,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page 
    } 

def create_site_history(site_id, user_id, change_type_id):
    new_history = SiteHistory(
        site_id=site_id,
        user_id=user_id,
        changed_at=datetime.utcnow(),
        change_type_id=change_type_id
    )
    db.session.add(new_history)
    db.session.commit()
    return new_history

def get_site_history_by_site(site_id):
    return db.session.query(SiteHistory).filter_by(site_id=site_id).all()

def delete_site_history(history_id):
    history = db.session.get(SiteHistory, history_id)
    if history:
        db.session.delete(history)
        db.session.commit()
        return True
    return False
