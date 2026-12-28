# Aprobaciones pendientes: guardar la solicitud y cerrar

Una aprobación no es un botón que reanuda dos veces. `pedir.py` pausa la
ejecución y guarda el estado y la versión del agente en SQLite con
`almacen.py`. `aprobar.py` reclama la solicitud con una actualización
atómica, comprueba que sea de la versión actual y reanuda, y
`tres_a_la_vez.py` lanza tres aprobaciones a la vez para ver que solo una
gana. `devoluciones.py` escribe el reembolso con una clave que impide
duplicarlo y `comprobar_aprobaciones.py` fija el flujo sin gastar. `que_guarda.py`
enseña que el estado guardado también guarda el contexto, y
`sin_proteccion.py` muestra el daño de reanudar el mismo estado dos veces.

```bash
uv run python 08-servicio/02-aprobaciones-pendientes/comprobar_aprobaciones.py
uv run python 08-servicio/02-aprobaciones-pendientes/que_guarda.py
uv run python 08-servicio/02-aprobaciones-pendientes/pedir.py
```

`comprobar_aprobaciones.py` y `que_guarda.py` no llaman a la API.
`pedir.py` y `aprobar.py` sí la llaman y necesitan la clave.
