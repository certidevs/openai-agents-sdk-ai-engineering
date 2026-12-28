# Sesiones: memoria de la conversación

`con_y_sin_sesion.py` manda la misma pregunta de seguimiento sin sesión y con una
`SQLiteSession`. `leer_elementos.py` abre el fichero con `sqlite3` y enseña que un
turno puede ocupar varias filas. `diez_turnos.py` mide los tokens de entrada de
una charla y después la repite con `SessionSettings(limit=6)`. `dos_clientes.py`
provoca el fallo del identificador repetido y `comprobar_sesiones.py` verifica sin
gastar la reanudación con la misma sesión y el `deshacer_turno`.

```bash
uv run python 06-sesiones-y-trazas/01-sesiones/comprobar_sesiones.py
uv run python 06-sesiones-y-trazas/01-sesiones/con_y_sin_sesion.py
```

`con_y_sin_sesion.py`, `diez_turnos.py` y `dos_clientes.py` llaman a la API;
`diez_turnos.py` es la que más entrada gasta, porque las normas viajan en cada
uno de sus once turnos. `leer_elementos.py` no llama a nadie, pero necesita el
`conversaciones.db` que escribe el primero.