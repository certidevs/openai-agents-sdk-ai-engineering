# Plantillas del módulo 1

Dos piezas para llevarse a un proyecto propio:

- [`configuracion.py`](configuracion.py): lee el entorno una sola vez y decide
  el modelo, las trazas y el `RunConfig`. Si falta la clave, falla con un
  mensaje claro en vez de un error raro de la API.
- [`aplicacion.py`](aplicacion.py): el esqueleto de la aplicación. Carga la
  configuración, monta un agente con una herramienta de solo lectura, ejecuta
  una pregunta e imprime la respuesta y los tokens de cada turno.

```bash
uv run python 01-fundamentos/plantillas/aplicacion.py "¿Dónde está el pedido 56233?"
```

Copia las dos piezas a tu proyecto, cambia `RUTA_DATOS`, las instrucciones y la
herramienta. `crear_agente(config, modelo=...)` acepta un modelo por
parámetro, que es lo que usan las pruebas para no llamar a la API.