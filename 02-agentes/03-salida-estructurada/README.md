# Salida estructurada

`clasificador.py` define el contrato con un modelo de Pydantic (`categoria`, `urgencia`, `pedido_id` y `resumen`) y lo pone en `output_type`. `ejecutar_lote.py` clasifica diez mensajes y los guarda en DuckDB junto al pedido que citan, y `revisar_avisos.py` lee la cola de los que hay que revisar a mano.

`probar_limites.py` fuerza los tres casos difíciles: dos números en el mensaje, ningún número y un número que no existe. `comprobar_salida.py` valida el objeto y el rechazo de una salida incompleta con `ScriptedModel`, sin llamar a la API.

```bash
uv run python 02-agentes/03-salida-estructurada/comprobar_salida.py
uv run python 02-agentes/03-salida-estructurada/ejecutar_lote.py
```