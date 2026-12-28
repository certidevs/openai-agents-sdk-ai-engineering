# Un agente con herramientas propias

`tienda.py` tiene cuatro herramientas con dueño: dos de lectura que comprueban que el pedido es del cliente que pregunta, una que lee las normas y una que registra una devolución. `agente.py` las junta en un agente y `primera_version.py` enseña el fallo que aparece cuando la herramienta recibe un identificador en vez del nombre.

`pruebas_mensajes.py` pasa seis mensajes reales y dice si se llamaron las herramientas que tocaban y cuáles estaba prohibido usar. `test_tienda.py` son las pruebas del módulo: se ejecutan con `uv run pytest` y no llaman a la API.

```bash
uv run pytest 03-herramientas/05-agente-con-herramientas/test_tienda.py -q
uv run python 03-herramientas/05-agente-con-herramientas/pruebas_mensajes.py
```

`pruebas_mensajes.py` deja `devoluciones.jsonl` y `respuestas.txt` en la carpeta del repositorio.