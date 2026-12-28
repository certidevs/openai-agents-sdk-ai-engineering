# Un agente de voz básico

`llamada.py` monta una llamada con `SingleAgentVoiceWorkflow`: transcribe, ejecuta el agente con
la identidad verificada de la clienta y guarda la respuesta en un `.wav`. `basico.py` contesta el
mensaje del buzón y `comparar.py` contesta el mismo mensaje con instrucciones para leer y para
oír. `numeros.py` encadena tres turnos con un número mal transcrito y un pedido ajeno, y
`prueba_llamada.py` lo comprueba con un modelo simulado, sin gastar.

```bash
uv sync --group voz
uv run python -m piper_tts.download_voices es_ES-davefx-medium --download-dir voces
uv run python 08-voz-y-produccion/02-agente-de-voz-basico/prueba_llamada.py
uv run python 08-voz-y-produccion/02-agente-de-voz-basico/basico.py
```

`basico.py`, `comparar.py` y `numeros.py` llaman a la API y leen los `.mp3` de `datos/buzon/`.
