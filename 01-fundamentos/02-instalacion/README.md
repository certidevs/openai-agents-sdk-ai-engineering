# Instalación y configuración

`ajustes.py` trae `elegir_modelo()`, que usa OpenAI por defecto y, si defines `SERVIDOR_LOCAL_URL`, apunta a un servidor local compatible. `comprobar_configuracion.py` dice qué versión hay instalada y con qué modelo se va a trabajar.

`trazas_locales.py` guarda la traza en un JSONL tuyo en vez de enviarla, `modelo_local.py` ejecuta un agente contra el servidor local, y los tres ficheros `error_*.py` reproducen los fallos típicos de instalación. `comprobar_sin_cuota.py` verifica el montaje con `ScriptedModel`.

```bash
uv run python 01-fundamentos/02-instalacion/comprobar_configuracion.py
uv run python 01-fundamentos/02-instalacion/comprobar_sin_cuota.py
```