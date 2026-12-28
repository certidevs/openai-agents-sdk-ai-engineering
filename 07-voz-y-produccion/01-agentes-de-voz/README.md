# Agentes de voz y en tiempo real

`tuberia.py` contesta el mensaje del buzón encadenando transcripción, agente y síntesis con
Piper, así que cada frase pasa por tu código antes de sonar. `tiempo_real.py` manda la misma
grabación a un `RealtimeAgent` y compara cuándo llega el primer fragmento y cuánto cuesta.
`prueba_voz.py` recorre la tubería con los dobles del SDK, sin llamar a ninguna API. `comun.py`
lleva las instrucciones, la herramienta y el reloj; `voz_piper.py`, el `TTSModel`.

```bash
uv sync --group voz
uv run python -m piper_tts.download_voices es_ES-davefx-medium --download-dir voces
uv run python 07-voz-y-produccion/01-agentes-de-voz/prueba_voz.py
uv run python 07-voz-y-produccion/01-agentes-de-voz/tuberia.py
```

Los dos últimos leen `datos/buzon/buzon-1.mp3` y escriben su respuesta en un `.wav`.
