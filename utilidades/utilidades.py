def formatear_linea(texto: str) -> str:
    # Pone la primera letra en mayúscula y quita espacios
    if not texto:
        return ""
    return texto.strip().capitalize()
