#Retorna los datos que se usan en los forms de site

from src.core.repositories import category_repository, conservation_state_repository, sites_repository
from src.core.repositories.tag_repository import get_all_tags

def get_common_data():
    """
    Obtiene datos comunes necesarios para formularios o pantallas de creación/edición.

    Retorna un diccionario con:
        - Categorías
        - Estados de conservación
        - Etiquetas

    Retorna:
        dict: {
            "categories": lista de categorías,
            "conservation_states": lista de estados de conservación,
            "tags": lista de etiquetas
        }
    """
    return {
        "categories": category_repository.list_categories(),
        "conservation_states": conservation_state_repository.list_conservation_states(),
        "tags": get_all_tags(),
    }

# Solo se envían ciudades o provincias que tengan algún sitio historico
def get_city_province_options():
    cities = sites_repository.get_cities()
    provinces = sites_repository.get_provinces()
    return cities, provinces
