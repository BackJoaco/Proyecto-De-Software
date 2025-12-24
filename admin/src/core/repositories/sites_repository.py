from src.core.database import db
from src.core.models.site import Site
from src.core.models.tag import Tag
from src.core.models.public_user import UsuarioPublico
from src.core.models.review import Review
from src.core.models.relations import user_favorite_sites
from datetime import date, datetime
from sqlalchemy import select, func
from src.core.models.category import Category
from src.core.models.conservation_state import ConservationState
from geoalchemy2 import WKTElement
from geoalchemy2.functions import ST_DWithin, ST_Transform, ST_Distance
from sqlalchemy import distinct
from src.core.repositories.site_image_repository import populate_image_urls


def list_sites(text=None, city=None, province=None, tag_ids=None, conservation_state=None,
               visible=None, date_from=None, date_to=None, order_by="name", direction="asc", page=1, per_page=25):
    query = db.session.query(Site).filter(Site.deleted_at.is_(None))
    """
    Obtiene una lista paginada de sitios historicos aplicando distintos filtros opcionales e intercambiables.

    Parámetros:
        text (str, opcional): Busca coincidencias en el nombre o descripción corta.
        city (str, opcional): Filtra por ciudad.
        province (str, opcional): Filtra por provincia.
        tag_ids (list[int], opcional): Lista de IDs de etiquetas a filtrar.
        conservation_state (int, opcional): ID del estado de conservación.
        visible (bool, opcional): Filtra por estado de visibilidad.
        date_from (date, opcional): Fecha mínima de registro.
        date_to (date, opcional): Fecha máxima de registro.
        order_by (str): Campo para ordenar 
        direction (str): Dirección del orden ("asc" o "desc").
        page (int): Número de página (para paginación).
        per_page (int): Cantidad de ítems por página.

    Retorna:
        tupla: (items, total_items)
            items (list[Site]): Lista de sitios filtrados.
            total_items (int): Cantidad total sin paginar.
    """

    if text:
        query = query.filter(
            (Site.name.ilike(f"%{text}%")) | (Site.short_description.ilike(f"%{text}%"))
        )
    if city:
        query = query.filter(Site.city.ilike(f"%{city}%"))
    if province:
        query = query.filter(Site.province.ilike(f"%{province}%"))
    if conservation_state:
        query = query.filter(Site.conservation_state_id == conservation_state)
    if visible is not None:
        query = query.filter(Site.visible == visible)
    if tag_ids:
        query = query.join(Site.tags).filter(Tag.id.in_(tag_ids))
    if date_from:
        query = query.filter(Site.registration_date >= date_from)
    if date_to:
        query = query.filter(Site.registration_date <= date_to)

    total_items = query.count()

    # Orden dinámico
    valid_fields = {
        "name": Site.name,
        "city": Site.city,
        "registration_date": Site.registration_date,
        "province": Site.province
    }

    field = valid_fields.get(order_by, Site.name)
    if direction == "desc":
        field = field.desc()

    query = query.order_by(field)

    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return items, total_items

def list_sites_api(page, per_page, name=None, description=None, city=None, province=None, tags=None, lat=None, lon=None, rad=None, order_by=None, favorites_only=False, user_id=None):
    """
    Lista sitios para la API pública con filtros, orden y paginación.

        Retorna:
        dict: Diccionario con:
            - "items" (list[Site]): Lista de sitios procesados con sus URLs de imágenes.
            - "total" (int): Total de sitios que cumplen los filtros.
            - "page" (int): Página actual.
            - "per_page" (int): Cantidad de ítems por página.
            - "pages" (int): Cantidad total de páginas.

    Notas:
        - `populate_image_urls(site)` devuelve el mismo sitio pero agregando
          un arreglo con las imágenes correspondientes a ese sitio.
    """

    query = db.session.query(Site).filter(Site.deleted_at.is_(None), Site.visible == True)

    if favorites_only and user_id is not None:
        query = db.session.query(Site).join(UsuarioPublico.favorite_sites).filter(UsuarioPublico.id==user_id)
    if name:
        query = query.filter((Site.name.ilike(f"%{name}%"))|(Site.short_description.ilike(f"%{name}%")))
    if description:
        query = query.filter(Site.full_description.ilike(f"%{description}%"))
    if city:
        query = query.filter(Site.city.ilike(f"%{city}%"))
    if province:
        query = query.filter(Site.province.ilike(f"%{province}%"))
    if tags:
        query = query.join(Site.tags).filter(Tag.name.in_(tags))
    if lat and lon and rad:
        point = WKTElement(f"POINT({lon} {lat})", srid=4326)
        query = query.filter(ST_DWithin(ST_Transform(Site.location,3857), ST_Transform(point,3857), rad*1000))
        distance_expr = ST_Distance(
            ST_Transform(Site.location, 3857),
            ST_Transform(point, 3857)
         )
        if(order_by is None):
            query = query.order_by(distance_expr.asc(), Site.id.asc())

    if order_by == "latest":
        query = query.order_by(Site.registration_date.desc(), Site.id.desc())
    elif order_by == "oldest":
        query = query.order_by(Site.registration_date.asc(), Site.id.asc())
    elif order_by == "rating-5-1":
        query = query.order_by(Site.average_rating.desc().nulls_last(), Site.id.desc())
    elif order_by == "rating-1-5":
        query = query.order_by(Site.average_rating.asc().nulls_first(), Site.id.asc())
    elif order_by == "most-viewed":
        query = query.order_by(Site.view_count.desc().nulls_last(), Site.id.desc())
    elif order_by == "most-favorited":
        query = query.order_by(Site.favorite_count.desc().nulls_last(), Site.id.desc())
    elif order_by == "name-asc":
        query = query.order_by(Site.name.asc(), Site.id.asc())
    elif order_by == "name-desc":
        query = query.order_by(Site.name.desc(), Site.id.desc())
    else:
        query = query.order_by(Site.name.asc(), Site.id.asc())

    total = query.count()
    query = query.offset((page - 1) * per_page).limit(per_page)
    sites = [populate_image_urls(site) for site in query.all()]

    return{
        "items": sites,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page

    }

def create_site(
    name: str,
    short_description: str,
    full_description: str,
    category_id: int,
    conservation_state_id: int,
    city: str | None = None,
    province: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    inauguration_year: int | None = None,
    registration_date: date | None = None,
    visible: bool = False,
    tag_ids: list[int] | None = None,
) -> Site:
    """
    Crea un nuevo sitio en la base de datos y lo retorna.

    La función también genera el punto geográfico (WKT) si vienen latitud y longitud,
    asigna etiquetas si se pasan IDs y usa la fecha actual si no se especifica
    `registration_date`.

    Parámetros:
        name (str): Nombre del sitio.
        short_description (str): Descripción corta.
        full_description (str): Descripción completa.
        category_id (int): ID de categoría.
        conservation_state_id (int): ID del estado de conservación.
        city (str, opcional): Ciudad del sitio.
        province (str, opcional): Provincia del sitio.
        latitude (float, opcional): Latitud.
        longitude (float, opcional): Longitud.
        inauguration_year (int, opcional): Año de inauguración.
        registration_date (date, opcional): Fecha de registro (por defecto, hoy).
        visible (bool): Si el sitio es visible o no.
        tag_ids (list[int], opcional): Lista de IDs de etiquetas a asignar.

    Retorna:
        Site: El sitio recién creado.
    """
    # Valido la fecha de registro
    if registration_date is None:
        registration_date = date.today()

    # 3) Crear instancia
    # Create a WKTElement from latitude and longitude
    location = None
    if latitude is not None and longitude is not None:
        location = WKTElement(f"POINT({longitude} {latitude})", srid=4326)

    new_site = Site(
        name=name,
        short_description=short_description,
        full_description=full_description,
        city=city,
        province=province,
        latitude=latitude,
        longitude=longitude,
        location=location,
        category_id=int(category_id),
        conservation_state_id=int(conservation_state_id),
        inauguration_year=int(inauguration_year) if inauguration_year is not None else None,
        registration_date=registration_date,
        visible=bool(visible),
    )

    # 4) Asignar 0..N tags (si no vienen, queda sin tags)
    if tag_ids:
        ids = [int(t) for t in tag_ids]
        tags = db.session.query(Tag).filter(Tag.id.in_(ids)).all()
        new_site.tags = tags

    # 5) Guardar
    db.session.add(new_site)
    db.session.commit()
    return new_site

def get_site_by_id(site_id: int):
    """
    Obtiene un sitio por su ID si no está eliminado.

    La función busca un registro en la tabla `Site` cuyo ID coincida
    y que no tenga `deleted_at` (es decir, que no esté marcado como eliminado).

    Parámetros:
        site_id (int): ID del sitio a buscar.

    Retorna:
        Site | None: El sitio encontrado o None si no existe.
    """
    site = db.session.query(Site).filter(Site.id==site_id,Site.deleted_at.is_(None)).first()
    if not site:
        return None
    site = populate_image_urls(site)
    return site

def update_site(
    site_id: int,
    name: str,
    short_description: str,
    full_description: str,
    category_id: int,
    conservation_state_id: int,
    city: str | None = None,
    province: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    inauguration_year: int | None = None,
    visible: bool = False,
    tag_ids: list[int] | None = None,
) -> Site | None:
    """
    Actualiza un sitio existente con los datos recibidos.

    La función busca el sitio por ID, actualiza sus campos, genera el punto
    geográfico (WKT) si vienen latitud y longitud, y reemplaza las etiquetas
    si se pasa una lista de IDs.

    Parámetros:
        site_id (int): ID del sitio a actualizar.
        name (str): Nombre del sitio.
        short_description (str): Descripción corta.
        full_description (str): Descripción completa.
        category_id (int): ID de la categoría.
        conservation_state_id (int): ID del estado de conservación.
        city (str, opcional): Ciudad.
        province (str, opcional): Provincia.
        latitude (float, opcional): Latitud del sitio.
        longitude (float, opcional): Longitud del sitio.
        inauguration_year (int, opcional): Año de inauguración.
        visible (bool): Si el sitio debe ser visible.
        tag_ids (list[int], opcional): Lista de IDs de etiquetas (se reemplazan todas).

    Retorna:
        Site | None: El sitio actualizado, o None si el sitio no existe.
    """
    # Buscar el sitio
    site = get_site_by_id(site_id)
    if not site:
        return None

    # Create a WKTElement from latitude and longitude
    location = None
    if latitude is not None and longitude is not None:
        location = WKTElement(f"POINT({longitude} {latitude})", srid=4326)

    # Actualizar campos
    site.name = name
    site.short_description = short_description
    site.full_description = full_description
    site.city = city
    site.province = province
    site.latitude = latitude
    site.longitude = longitude
    site.location = location
    site.category_id = int(category_id)
    site.conservation_state_id = int(conservation_state_id)
    site.inauguration_year = int(inauguration_year) if inauguration_year is not None else None
    site.visible = bool(visible)

    # Actualizar tags
    if tag_ids is not None:  # si viene la lista, actualizo
        ids = [int(t) for t in tag_ids]
        tags = db.session.query(Tag).filter(Tag.id.in_(ids)).all()
        site.tags = tags

    # Guardar cambios
    db.session.commit()
    return site

def delete_site(site_id: int):
    """
    Marca un sitio como eliminado (soft delete).

    La función busca el sitio por su ID.  
    Si existe y aún no está eliminado, le asigna `deleted_at` con la fecha
    actual y modifica el nombre agregando un sufijo (_borrado_) para evitar conflictos
    de unicidad. Luego guarda los cambios.

    Parámetros:
        site_id (int): ID del sitio a eliminar.

    Retorna:
        bool: 
            - True si el sitio se marcó como eliminado.
            - False si no existe o ya estaba eliminado.
    """
    site = db.session.query(Site).get(site_id)
    if site and site.deleted_at is None:
        site.deleted_at=datetime.utcnow()
        site.name = site.name + "_borrado_" + str(site.id)
        db.session.commit()
        return True
    return False

def get_site_by_name(name: str) -> Site | None:
    """
    Obtiene un sitio por su nombre si no está eliminado.

    La función busca el primer sitio cuyo nombre coincida exactamente
    y que no tenga `deleted_at` (soft delete).

    Parámetros:
        name (str): Nombre del sitio a buscar.

    Retorna:
        Site | None: El sitio encontrado o None si no existe.
    """
    return db.session.query(Site).filter(Site.name == name, Site.deleted_at.is_(None)).first()

def get_provinces():
    """
    Obtiene la lista de provincias presentes en los sitios.

    La función consulta todas las provincias distintas (no nulas) registradas
    en la tabla `Site`, las ordena alfabéticamente y devuelve una lista simple
    de strings.

    Retorna:
        list[str]: Lista de provincias sin repetir.
    """
    provinces = [r[0] for r in db.session.query(distinct(Site.province)).filter(Site.province != None).order_by(Site.province).all()]
    return provinces

def get_cities():
    """
    Obtiene la lista de ciudades presentes en los sitios.

    La función consulta todas las ciudades distintas (no nulas) registradas
    en la tabla `Site`, las ordena alfabéticamente y devuelve una lista
    simple de strings.

    Retorna:
        list[str]: Lista de ciudades sin repetir.
    """
    cities = [r[0] for r in db.session.query(distinct(Site.city)).filter(Site.city != None).order_by(Site.city).all()]
    return cities

def increment_view_count(site_id: int):
    """
    Incrementa el contador de vistas de un sitio.

    Parámetros:
        site_id (int): ID del sitio a incrementar.

    Retorna:
        bool: True si se incrementó correctamente, False si el sitio no existe.
    """
    site = db.session.query(Site).filter(Site.id == site_id, Site.deleted_at.is_(None)).first()
    if site:
        if site.view_count is None:
            site.view_count = 0
        site.view_count += 1
        db.session.commit()
        return True
    return False
