"""Repository para operaciones CRUD sobre el modelo Tag.

Contiene funciones que exponen operaciones comunes sobre la tabla `tags`.
Las funciones usan `db.session` y capturan `IntegrityError` cuando corresponde.
"""

from src.core.models.tag import Tag
from src.core.models.site import Site
from src.core.models.relations import site_tags
from src.core.database import db
import re
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError


def search_tags(name=None, order_by="name", direction="asc", page=1, per_page=25):
    """Filtra y pagina tags segun los criterios indicados."""
    
    order_by = (order_by or "name").lower()
    if order_by not in {"name", "created_at"}:
        order_by = "name"

    direction = (direction or "asc").lower()
    if direction not in {"asc", "desc"}:
        direction = "asc"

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

    query = db.session.query(Tag)

    if name:
        pattern = f"%{name.strip()}%"
        query = query.filter(Tag.name.ilike(pattern))

    total_items = query.count()

    if order_by == "created_at" and hasattr(Tag, "created_at"):
        order_column = getattr(Tag, "created_at")
    else:
        order_column = func.lower(Tag.name)

    if direction == "asc":
        query = query.order_by(order_column.asc())
    else:
        query = query.order_by(order_column.desc())

    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, total_items


def get_all_tags():
    """Recupera todos los tags de la base de datos.

    Returns:
        list[Tag]: Lista con todas las instancias de Tag.
    """
    return db.session.query(Tag).all()

def get_tag_by_id(tag_id: int):
    """Recupera un tag por su identificador.

    Args:
        tag_id (int): Identificador del tag.

    Returns:
        Tag | None: Instancia de Tag si existe, o None si no se encuentra.
    """
    return db.session.get(Tag, tag_id)

def is_tag_in_use_by_active_site(tag_id: int) -> bool:
    """
    Verifica si un tag está asociado al menos a un sitio
    que NO esté lógicamente eliminado (deleted_at IS NULL).
    """
    query = db.session.query(Site.id).join(Site.tags).filter(
        (Tag.id == tag_id) &
        (Site.deleted_at == None)
    )
    result = query.first()
    return bool(result)

def slugify(name: str) -> str:
    """Convierte un nombre legible en un slug válido para URLs.

    Reglas aplicadas:
    - Pasa a minúsculas.
    - Reemplaza secuencias de espacios por guiones.
    - Elimina cualquier carácter que no sea a-z, 0-9 o guion.

    Args:
        name (str): Nombre a convertir.

    Returns:
        str: Slug resultante.
    """
    slug = name.lower()
    slug = re.sub(r'\s+', '-', slug)  # espacios → guiones
    slug = re.sub(r'[^a-z0-9\-]', '', slug)  # solo letras, números y guiones
    return slug

def create_tag(name: str):
    """Crea y persiste un nuevo Tag en la base de datos.

    Primero genera un slug a partir del nombre y persiste la entidad. Si la
    operación falla por una violación de integridad (p. ej. nombre duplicado
    por una restricción UNIQUE), se realiza rollback y se devuelve None.

    Args:
        name (str): Nombre del tag a crear.

    Returns:
        Tag | None: Instancia creada o None si hay conflicto/violación de integridad.
    """
    try:
        slug = slugify(name)
        tag = Tag(name=name, slug=slug)
        db.session.add(tag)
        db.session.commit()
        return tag
    except IntegrityError:
        db.session.rollback()
        return None

def update_tag(tag_id: int, name: str):
    """Actualiza el nombre (y slug) de un Tag existente.

    Args:
        tag_id (int): ID del tag a actualizar.
        name (str): Nuevo nombre.

    Returns:
        Tag | None: Tag actualizado, o None si no existe o si hay conflicto de integridad.
    """
    # Obtener el tag usando la sesión (consistente con el resto del repositorio)
    tag = db.session.get(Tag, tag_id)
    if not tag:
        return None
    try:
        tag.name = name
        tag.slug = slugify(name)
        db.session.commit()
        return tag
    except IntegrityError:
        db.session.rollback()
        return None

def delete_tag(tag_id: int):
    """Elimina un tag por su id.

    Args:
        tag_id (int): ID del tag a eliminar.

    Returns:
        bool: True si se eliminó, False si no existía.
    """
    tag = db.session.get(Tag, tag_id)
    if tag:
        db.session.delete(tag)
        db.session.commit()
        return True
    return False
