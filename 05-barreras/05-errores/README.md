# Errores y límites de una ejecución

`provocar_fallos.py` provoca los cinco fallos del SDK, cuatro de ellos con modelos simulados: turnos agotados, herramienta caída, tiempo superado, salida inválida y barrera disparada. El del tiempo sí llama a la API, con un tiempo límite de cero coma cero un segundos.

`timeout_herramienta.py` compara las dos maneras de tratar un tiempo agotado en una herramienta, y `atencion_con_reserva.py` añade un manejador de errores y una respuesta de reserva que no promete nada.

```bash
uv run python 05-barreras/05-errores/provocar_fallos.py
uv run python 05-barreras/05-errores/timeout_herramienta.py
```