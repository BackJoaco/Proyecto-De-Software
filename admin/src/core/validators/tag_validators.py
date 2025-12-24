import re
from typing import Tuple, Dict


NAME_PATTERN = re.compile(r'^[A-Za-zÀ-ÿ0-9\s\-]+$')


def validate_tag_name(name: str) -> Tuple[bool, str]:
	"""Valida un nombre de tag.

	Reglas aplicadas:
	- Debe ser string no vacío después de strip().
	- Longitud mínima 3 y máxima 50.
	- Solo letras (incluye acentos), números, espacios y guiones.

	Args:
		name: Valor del nombre recibido desde el formulario.

	Returns:
		Tuple[bool, str]: (es_valido, mensaje_error). Si es válido, mensaje_error es None o ''.
	"""
	if name is None:
		return False, "El nombre es obligatorio."

	name = name.strip()
	if name == "":
		return False, "El nombre es obligatorio."

	if len(name) < 3:
		return False, "El nombre debe tener al menos 3 caracteres."

	if len(name) > 50:
		return False, "El nombre no puede superar los 50 caracteres."

	if not NAME_PATTERN.match(name):
		return False, "Solo se permiten letras, números, espacios y guiones."

	return True, ""


def validate_tag_payload(data: Dict) -> Tuple[bool, Dict[str, str]]:
	"""Valida un payload de tag (por ejemplo request.form).

	Args:
		data: Diccionario con campos del tag. Se espera que contenga 'name'.

	Returns:
		Tuple[bool, Dict[str,str]]: (es_valido, errores). errores es un dict campo->mensaje.
	"""
	errors = {}
	name = data.get('name') if isinstance(data, dict) else None
	ok, msg = validate_tag_name(name)
	if not ok:
		errors['name'] = msg

	return (len(errors) == 0), errors

