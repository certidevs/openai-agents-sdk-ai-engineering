# Tu primer agente

`probar_devoluciones.py` monta el agente Devoluciones con la política de la tienda en las instrucciones y una herramienta de solo lectura, y ejecuta tres consultas: una que la política cubre, una que no cubre y un intento de que ignore la política. Cambia la versión con `inicial` o `ajustada` y compara el comportamiento.

`comprobar_agente.py` repite el montaje con `ScriptedModel` y comprueba qué recibe el modelo, sin llamar a la API.

```bash
uv run python 01-fundamentos/03-primer-agente/probar_devoluciones.py ajustada
uv run python 01-fundamentos/03-primer-agente/comprobar_agente.py
```