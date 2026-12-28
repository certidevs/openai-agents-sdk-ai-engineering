# Plantillas del módulo 7

Dos piezas para llevar a un proyecto propio. Ninguna llama a la API.

## `comprobaciones.py`

El programa que ejecuta la lista de comprobación. `Lista` guarda los puntos que tú escribes
como funciones que no devuelven nada si todo va bien y dicen qué falta si no;
acepta funciones normales y `async def`. `ejecutar` pasa todos, rodea cada uno de
un `try` y devuelve cuántos faltan, y `informe` escribe la tabla con el motivo de
cada falta. Como el informe sale con código de salida, se puede poner tal cual en
la integración continua.

```bash
uv run python 07-voz-y-produccion/plantillas/comprobaciones.py
```

```python
lista = Lista()
lista.anadir("aprobaciones", aprobaciones)
lista.anadir("trazas", trazas)
faltan = lista.ejecutar()
print(lista.informe())
sys.exit(1 if faltan else 0)
```

## `interruptor.py`

El apagado a mano. `Interruptor` es un fichero: si existe, el sistema está apagado y
`atender` contesta la reserva sin llamar a tu función. Si esa función revienta, el
fallo no sale, se apunta el motivo en el registro y también contesta la reserva.

```bash
uv run python 07-voz-y-produccion/plantillas/interruptor.py
```

```python
interruptor = Interruptor(Path("apagado"))
destino, texto = await atender(interruptor, RESERVA, mi_funcion, mensaje,
                               registro=Path("paradas.jsonl"))
```

En producción el interruptor estaría donde lo vean todos los servidores, como una fila
de la base de datos, pero la idea es la misma: crear un fichero para apagar y borrarlo
para encender, sin desplegar nada.

Las pruebas de las dos piezas están en [`../tests`](../tests):
`test_comprobaciones.py` e `test_interruptor.py`.
