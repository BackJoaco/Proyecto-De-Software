# Saco a un helper el manejo de filtros para no repetir en el controller

from datetime import datetime
from typing import Dict, Any, List, Optional

# Se renombra a una función pública sin el guion bajo
def get_and_normalize_site_filters_and_pagination(request_source: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extrae y normaliza los filtros usados para listar sitios.

    La función toma los valores del request (GET o POST) y los convierte
    a tipos adecuados: enteros, booleanos, fechas y listas. También asegura
    valores válidos para la paginación y preserva los filtros originales
    para poder mostrarlos en el template.

    Parámetros:
        request_source (dict): Diccionario tipo request.form o request.args
                               con los parámetros enviados por el usuario.

    Retorna:
        dict: Diccionario con los filtros normalizados:
            - text (str | None)
            - city (str | None)
            - province (str | None)
            - visible (bool | None)
            - conservation_state (int | None)
            - date_from (date | None)
            - date_to (date | None)
            - tag_ids (list[int] | None)
            - page (int)
            - original_filters (dict): valores crudos del request

    Detalles importantes:
        - El parámetro "visible" se convierte a boolean si proviene de strings como
          "true", "1", "yes".
        - Las fechas se convierten desde formato "YYYY-MM-DD".
        - Si date_from > date_to, se intercambian automáticamente.
        - Si page es inválido o menor a 1, se usa 1.
        - Las etiquetas (tag_ids) se convierten a una lista de enteros.
        - También se soporta request.getlist() para múltiples tags.
    """
    # 1. Leer filtros del request
    filters = {
        "text": request_source.get("text"),
        "city": request_source.get("city"),
        "province": request_source.get("province"),
        "tags": request_source.getlist("tag_ids"),
        "conservation_state": request_source.get("conservation_state"),
        "date_from": request_source.get("date_from"),
        "date_to": request_source.get("date_to"),
        "visible": request_source.get("visible"),
        "page": request_source.get("page")
    }
    
    # Variables normalizadas
    normalized: Dict[str, Any] = {
        "text": filters["text"],
        "city": filters["city"],
        "province": filters["province"],
    }
    
    # 2. Normalizar visible a boolean
    if filters["visible"] is not None:
        normalized["visible"] = filters["visible"].lower() in ["true", "1", "yes"]
    else:
        normalized["visible"] = None

    # 3. Normalizar conservation_state a int
    normalized["conservation_state"] = None
    if filters["conservation_state"]:
        try:
            normalized["conservation_state"] = int(filters["conservation_state"])
        except ValueError:
            pass # Si es inválido, queda como None

    # 4. Normalizar fechas a datetime.date
    date_from = None
    date_to = None
    if filters["date_from"]:
        try:
            date_from = datetime.strptime(filters["date_from"], "%Y-%m-%d").date()
        except ValueError:
            pass
            
    if filters["date_to"]:
        try:
            date_to = datetime.strptime(filters["date_to"], "%Y-%m-%d").date()
        except ValueError:
            pass
    
    if date_from and date_to and date_from > date_to:
        date_from, date_to = date_to, date_from
            
    normalized["date_from"] = date_from
    normalized["date_to"] = date_to
            
    # 5. Normalizar tag_ids a lista de enteros
    normalized["tag_ids"] = [int(t) for t in filters["tags"]] if filters["tags"] else None

    # 6. Normalizar page a entero positivo mayor a 0
    normalized["page"] = 1
    if filters["page"]:
        try:
            page_value = int(filters["page"])
            if page_value > 0:
                normalized["page"] = page_value
        except ValueError:
            pass  # Si no es entero, queda en 1
    
    # 7. Guardar los strings originales para el template (solo necesarios en index)
    normalized["original_filters"] = filters 
    
    return normalized