# Cómo se ejecuta un agente: el bucle y sus resultados

`formas_de_ejecutar.py` muestra las tres formas de ejecutar (síncrona, asíncrona y en flujo) con un modelo simulado, así que se puede ejecutar sin gastar. `error_run_sync.py` reproduce el error de llamar a `run_sync` dentro de un bucle de eventos ya abierto, y `limite_turnos.py` enseña `MaxTurnsExceeded` y lo que se conserva cuando salta.

`consulta_async.py` y `bucle_real.py` sí llaman a la API: el primero con una ejecución sencilla y el segundo con dos consultas encadenadas, para ver `new_items`, los turnos y los tokens. `celda_en_cuaderno.ipynb` es la celda que se usa en el cuaderno, donde `await` funciona sin `asyncio.run`.

```bash
uv run python 01-fundamentos/04-ejecucion/formas_de_ejecutar.py
uv run python 01-fundamentos/04-ejecucion/limite_turnos.py
```