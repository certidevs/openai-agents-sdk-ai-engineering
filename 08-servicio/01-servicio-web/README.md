# Servicio web: el agente contesta a varios clientes

Publica el agente de la tienda con FastAPI en `servidor.py`. La identidad
sale de la credencial, nunca del cuerpo de la petición, y cada cliente
tiene su `SQLiteSession`. La respuesta llega en flujo a `web/index.html`
y cerrar la página cancela la ejecución. `tienda.py` define las cuentas y
el agente, `comprobar_servicio.py` verifica sin gastar que una credencial
falsa da 401 y que cada cliente ve solo su historial, y `dos_clientes.py`,
`corta.py` y `sin_cancelar.py` prueban el servicio ya en marcha. `mal.py`
muestra el error de llamar a `run_sync` dentro de `async def`.

```bash
uv run python 08-servicio/01-servicio-web/comprobar_servicio.py
uv run uvicorn servidor:app --app-dir 08-servicio/01-servicio-web
```

`comprobar_servicio.py` no llama a la API. El resto llama a la API y
necesita la clave y los datos de Brújula.
