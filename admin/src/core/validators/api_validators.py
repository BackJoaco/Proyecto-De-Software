from datetime import date

def validate_params(params):
    """
    Lee los parámetros comunes del request y devuelve:
    - params saneados
    - dict de errores si hay
    """
    clean = {}
    errors = {}

    # limpiar parametros
    if 'name' in params:
        clean['name'] = str(params['name']).strip()
    if 'description' in params:
        clean['description'] = str(params['description']).strip()
    if 'city' in params:
        clean['city'] = str(params['city']).strip()
    if 'province' in params:
        clean['province'] = str(params['province']).strip()

    if 'favorites_only' in params:
        fav_raw = str(params['favorites_only']).strip().lower()
        if fav_raw in ['1', 'true', 'yes']:
            clean['favorites_only'] = True
        elif fav_raw in ['0', 'false', 'no']:
            clean['favorites_only'] = False
        else:
            errors['favorites_only'] = "Must be a boolean value."
    

    if "tags" in params:
        tags_raw = params["tags"]
        if isinstance(tags_raw, str):
            clean["tags"] = [t.strip() for t in tags_raw.split(",") if t.strip()]
        else:
            errors["tags"] = "Tags must be a comma-separated string."

    pagination_clean, pagination_errors = validate_pagination_params(params)
    clean.update(pagination_clean)
    errors.update(pagination_errors)

    # lat 
    if 'lat' in params:
        try:
            clean['lat'] = float(params.get('lat', 0))
            if clean['lat'] < -90 or clean['lat'] > 90:
                errors['lat'] = "Must be a valid latitude."
        except ValueError:
            errors['lat'] = "Must be a float."
    
    # lon
    if 'lon' in params:
        try:
            clean['lon'] = float(params.get('lon', 0))
            if clean['lon'] < -180 or clean['lon'] > 180:
                errors['lon'] = "Must be a valid longitude."
        except ValueError:
            errors['lon'] = "Must be a float."
    
    #rad 
    if 'rad' in params:
        try:
            clean['rad'] = float(params.get('rad', 10))
            if clean['rad'] < 0:
                errors['rad'] = "Must be greater than or equal to 0."
        except ValueError:
            errors['rad'] = "Must be a float."

    # order_by
    allowed_order_by = ['latest', 'oldest', 'rating-5-1', 'rating-1-5', 'most-viewed', 'most-favorited', 'name-asc', 'name-desc']
    if 'order_by' in params:
        if params['order_by'] not in allowed_order_by:
            errors['order_by'] = f"Must be one of {', '.join(allowed_order_by)}."
        else:
            clean['order_by'] = params['order_by']

    return clean, errors

def validate_pagination_params(params):
    """
    Valida los parámetros de paginación page y per_page.
    Retorna (is_valid, error_message)
    """
    clean = {}
    errors = {}

    #page 
    try: 
        clean['page'] = int(params.get('page', 1))
        if clean['page'] < 1:
            errors['page'] = "Must be greater than 0."
    except ValueError:
        errors['page'] = "Must be an integer."
    
    # per_page
    try:
        clean['per_page'] = int(params.get('per_page', 10))
        if clean['per_page'] < 1 or clean['per_page'] > 100:
            errors['per_page'] = "Must be between 1 and 100."
    except ValueError:
        errors['per_page'] = "Must be an integer."

    return clean, errors
    
def validate_ids(params, id_fields):
    """
    Valida que los campos en id_fields sean enteros positivos.
    Retorna (cleaned_ids, errors)
    """
    clean = {}
    errors = {}

    for field in id_fields:
        if field not in params:
            errors[field] = "This field is required."
            continue
        try:
            value = int(params[field])
            if value < 1:
                errors[field] = "Must be a positive integer."
            else:
                clean[field] = value
        except ValueError:
            errors[field] = "Must be an integer."
            
    return clean, errors
