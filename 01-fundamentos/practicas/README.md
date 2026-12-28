# Prácticas del módulo 1

Dos prácticas nuevas para practicar el montaje de un agente y la lectura de su
resultado. Ninguna llama a la API: las dos usan un modelo simulado con
`ScriptedModel`, así que no gastan saldo y se pueden ejecutar las veces que
haga falta.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Montar el agente con su política y comprobarlo sin gastar |
| `practica_2.py` | Leer el rastro de una ejecución y respetar `max_turns` |

El enunciado está al principio de cada fichero y las comprobaciones, al final.
Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

```bash
uv run python 01-fundamentos/practicas/practica_1.py
uv run python 01-fundamentos/practicas/practica_2.py
```

Mientras queden funciones sin resolver, el script para con un
`NotImplementedError`. La solución de cada una está en `soluciones/`, y también
se puede ejecutar:

```bash
uv run python 01-fundamentos/practicas/soluciones/practica_1_resuelta.py
```

Las dos leen `datos/`, que se descarga con `uv run python datos/descargar.py`.