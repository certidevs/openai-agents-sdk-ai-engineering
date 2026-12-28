# Agentes como herramientas

`comparar_una_voz.py` hace la misma consulta de dos maneras: con traspaso, donde el especialista cierra, y con `as_tool`, donde `Recepcion` firma la respuesta y solo recibe los campos que declares. Al final compara quién habló, qué recibió y cuántos tokens costó cada manera.

`dos_especialistas.py` consulta a dos especialistas en paralelo desde una sola respuesta del modelo y suma los tokens de las tres ejecuciones. `comprobar_entrada.py` prueba, sin gastar, que el especialista solo ve lo que pasa por el contrato de entrada.

```bash
uv run python 04-orquestacion/02-agentes-como-herramientas/comprobar_entrada.py
uv run python 04-orquestacion/02-agentes-como-herramientas/comparar_una_voz.py
```