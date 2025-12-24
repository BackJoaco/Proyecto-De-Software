from src.core.database import db
from sqlalchemy import text

def get_provinces():
    """
    Obtiene todas las provincias con sus IDs.
    Retorna una lista de tuplas: (id, province_name)
    """
    result = db.session.execute(text("SELECT id, province FROM provinces ORDER BY province"))
    return [(row.id, row.province) for row in result]

def get_cities(id_province):
    """
    Obtiene todas las ciudades de una provincia usando la sesión de SQLAlchemy.
    Retorna una lista de nombres de ciudades.
    """
    query = text("SELECT city FROM cities WHERE id_province = :id_province ORDER BY city")
    result = db.session.execute(query, {"id_province": id_province})
    return result.scalars().all()