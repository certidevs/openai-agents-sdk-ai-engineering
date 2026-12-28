# Barreras en las herramientas

`proteger_herramientas.py` tapa un teléfono en la salida de una herramienta y frena un reembolso que pasa de 100 € antes de ejecutarla, con un mensaje que el modelo puede usar. `cortar_herramienta.py` muestra la otra opción: `raise_exception`, que para la ejecución entera.

`comprobar_herramientas.py` verifica las dos barreras con `ScriptedModel` y comprueba que ningún reembolso se ejecutó de verdad. Se puede ejecutar sin gastar.

```bash
uv run python 05-barreras/02-barreras-de-herramientas/comprobar_herramientas.py
uv run python 05-barreras/02-barreras-de-herramientas/proteger_herramientas.py
```