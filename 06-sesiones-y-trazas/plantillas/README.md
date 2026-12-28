# Plantillas del módulo 6

Dos piezas para llevar a un proyecto propio. Ninguna llama a la API.

## `memoria.py`

Un almacén de conversaciones. `Memoria.abrir(cliente, chat)` deriva el
identificador de la conversación de esos dos datos, así que dos clientes que
manden el mismo identificador por la web no se leen la conversación.
`recortar_por_turnos` deja los últimos N turnos enteros, que es lo que necesita
`session_input_callback`: el límite del SDK cuenta elementos y puede partir un
turno por la mitad. `deshacer_turno` quita elementos hasta llegar al mensaje del
cliente y `borrar` limpia esa conversación sin tocar las demás.
`entrada_limitada` te devuelve un `RunConfig` ya montado con el recorte puesto.

```bash
uv run python 06-sesiones-y-trazas/plantillas/memoria.py
```

```python
memoria = Memoria("conversaciones.db")
sesion = memoria.abrir(cliente=cliente, chat=chat)
await memoria.deshacer_turno(sesion)
resultado = await Runner.run(agente, mensaje, session=sesion,
                             run_config=memoria.entrada_limitada(sesion, turnos=6))
```

## `informe_casos.py`

Un evaluador de casos con su informe. `evaluar` recibe una función `ejecutar` que
escribes tú y una lista de versiones, ejecuta los casos varias veces y guarda
cada respuesta con sus tokens. `cumple` es la regla en código y `informe` escribe
la tabla: aciertos por caso, quién gana, longitud media y coste. `escribir` y
`leer` guardan y recuperan la pasada en un JSON, para comparar dos de ellas.

```bash
uv run python 06-sesiones-y-trazas/plantillas/informe_casos.py
```

```python
ejecuciones = evaluar(casos, mi_funcion, ("A", "B"), veces=3)
escribir(Path("informe.json"), ejecuciones)
print(informe(ejecuciones, tarifas=(0.10, 0.50)))
```

La regla falla si la respuesta es correcta pero usa palabras que no has previsto,
y entonces lo que hay que corregir es el caso, no el agente. Por eso `cumple` y
`informe` están separados de `evaluar`: se puede cambiar uno sin tocar la otra.

Las pruebas de las dos piezas están en [`../tests`](../tests):
`test_memoria.py` e `test_informe_casos.py`.