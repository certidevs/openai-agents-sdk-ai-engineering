# Herramientas de función

`pedidos.py` convierte una función en herramienta con `@function_tool`, con su contexto tipado y su docstring. `ejecutar_pedidos.py` enseña a mirar lo que ve el modelo: `name`, `description` y `params_json_schema`.

`descripciones.py` mide cuántas veces el modelo llama a la herramienta con y sin descripción buena, sobre diez mensajes reales. `fallos.py` compara los tres comportamientos cuando la herramienta falla: el error tal cual, un aviso propio y dejar que la ejecución pare. `comprobar_pedidos.py` verifica la llamada con `ScriptedModel`, sin gastar.

```bash
uv run python 03-herramientas/01-herramientas-de-funcion/comprobar_pedidos.py
```