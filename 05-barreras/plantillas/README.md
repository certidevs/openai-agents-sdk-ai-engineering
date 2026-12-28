# Plantillas del módulo 5

[`cliente_reintentos.py`](cliente_reintentos.py): un cliente con reintentos,
registro y respuesta de reserva. `llamar` ejecuta una operación, apunta cada
intento con su duración y su error, y solo repite los errores que le digas. Si
se agotan los intentos, el caso queda en `pendientes` y sale el último error.
`con_reserva` es la misma cosa, pero devuelve un texto de reserva en vez de
dejar al cliente sin respuesta: un texto que no promete nada. `resumen()` cuenta
los intentos por operación y `guardar()` los deja en un JSONL.

```bash
uv run python 05-barreras/plantillas/cliente_reintentos.py
```

Envuelve lo que llama a un modelo o a un sistema externo, y apunta también lo
que funciona, no solo lo que falla:

```python
cliente = Reintentos(
    intentos=3,
    espera=0.5,
    reintentar=(ConnectionError, TimeoutError),
)
texto = cliente.con_reserva(preguntar_al_agente, RESERVA, mensaje)
cliente.guardar(Path("intentos.jsonl"))
```

La reserva es para el cliente; los pendientes, para ti. Si un caso lleva dos
días en `pendientes`, la operación no es fiable y hay que mirarla.