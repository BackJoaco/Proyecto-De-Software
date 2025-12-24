# validators/site_validators.py
from typing import List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from src.core.repositories import conservation_state_repository, category_repository

CURRENT_YEAR = datetime.now().year

class SiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    short_description: str = Field(min_length=1, max_length=280)
    full_description: str = Field(min_length=1, max_length=280)

    city: str = Field(min_length=1, max_length=100)
    province: str = Field(min_length=1, max_length=100)

    latitude: float 
    longitude: float

    category_id: int
    conservation_state_id: int

    inauguration_year: int = Field(ge=1500, le=CURRENT_YEAR)
    visible: bool

    tag_ids: List[int] = []

    @field_validator("name", "short_description", "full_description", "city", "province")
    @classmethod
    def strip_required(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Este campo es obligatorio y no puede estar vacío.")
        return v

    @field_validator("latitude")
    @classmethod
    def lat_range(cls, v: float) -> float:
        if not (-90 <= v <= 90):
            raise ValueError("Latitud debe estar entre -90 y 90")
        return v

    @field_validator("longitude")
    @classmethod
    def lon_range(cls, v: float) -> float:
        if not (-180 <= v <= 180):
            raise ValueError("Longitud debe estar entre -180 y 180")
        return v


def parse_form_to_input(form) -> dict:
    """
    Convierte los valores enviados desde un formulario HTML en un diccionario
    listo para crear o validar un sitio.

    Normaliza valores opcionales, convierte strings vacíos en None,
    transforma números, procesa el booleano "visible" y obtiene la lista
    de etiquetas como enteros.
    """
    visible = str(form.get("visible", "")).lower() in ("true", "1", "on", "yes", "si", "sí")

    def to_float_opt(s):
        if not s or str(s).strip() == "":
            return None
        return float(str(s).strip())

    def to_int_opt(s):
        if not s or str(s).strip() == "":
            return None
        return int(str(s).strip())

    tag_ids = [int(x) for x in form.getlist("tag_ids") if str(x).strip()]

    return {
        "name": form.get("name"),
        "short_description": form.get("short_description"),
        "full_description": form.get("full_description"),
        "city": form.get("city"),
        "province": form.get("province"),
        "latitude": to_float_opt(form.get("latitude")),
        "longitude": to_float_opt(form.get("longitude")),
        "category_id": to_int_opt(form.get("category_id")),
        "conservation_state_id": to_int_opt(form.get("conservation_state_id")),
        "inauguration_year": to_int_opt(form.get("inauguration_year")),
        "visible": visible,
        "tag_ids": tag_ids,
    }


def validate_references(dto: SiteCreate) -> dict:
    """
    Valida que las referencias externas del sitio existan en la base de datos.

    Verifica que:
        - La categoría exista
        - El estado de conservación exista

    Parámetros:
        dto (SiteCreate): DTO validado por Pydantic con los datos del sitio.

    Retorna:
        dict: Diccionario con errores. Vacío si todo es válido.
    """
    errs = {}
    if not category_repository.exists(dto.category_id):
        errs["category_id"] = "Categoría inexistente"
    if not conservation_state_repository.exists(dto.conservation_state_id):
        errs["conservation_state_id"] = "Estado de conservación inexistente"
    return errs
