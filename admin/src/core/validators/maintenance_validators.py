def validate_maintenance_message(message, max_length=50):
    """
    Valida la longitud del mensaje de mantenimiento.
    Retorna (is_valid, error_message)
    """
    if not message:
        return True, None  # Mensaje vacío es válido (opcional)

    if len(message) > max_length:
        return False, f"El mensaje de mantenimiento no puede exceder {max_length} caracteres."

    return True, None
