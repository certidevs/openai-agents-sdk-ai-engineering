def coste_envio(total, destino, urgente=False):
    """Coste del envío en euros, según la política de envíos de la tienda."""
    if destino in ("canarias", "ceuta", "melilla"):
        return 12.95
    if urgente:
        return 8.95
    if total > 60:
        return 0.0
    return 4.95
