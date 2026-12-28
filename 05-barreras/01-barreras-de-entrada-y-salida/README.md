# Barreras de entrada y de salida

`filtrar_mensajes.py` pasa seis mensajes por dos barreras de entrada: un revisor con modelo, que cuesta una llamada por mensaje, y una barrera de código, que no cuesta nada. Cuenta aciertos, bloqueos buenos y falsos positivos.

`paralelo_vs_bloqueante.py` mide cuántos tokens gasta el agente caro cuando la barrera va en paralelo y cuando bloquea. `barrera_salida.py` compara cada importe de la respuesta con los que hay en los datos y corta si aparece uno inventado. `comprobar_barreras.py` prueba las dos sin gastar.

```bash
uv run python 05-barreras/01-barreras-de-entrada-y-salida/comprobar_barreras.py
uv run python 05-barreras/01-barreras-de-entrada-y-salida/filtrar_mensajes.py
```