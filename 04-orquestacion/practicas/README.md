# Prácticas del módulo 4

Dos prácticas nuevas sobre varios agentes. Las dos usan modelos simulados, así
que no gastan saldo y se pueden ejecutar las veces que haga falta.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Dos especialistas consultados en paralelo |
| `practica_2.py` | Cortar un ciclo de traspasos y saber dónde se quedó |

El enunciado está al principio de cada fichero y las comprobaciones, al final.
Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

```bash
uv run python 04-orquestacion/practicas/practica_1.py
uv run python 04-orquestacion/practicas/practica_2.py
```

En la segunda, `error.run_data` guarda lo que había cuando saltó el límite: la
entrada, el último agente y las respuestas parciales. Es lo que necesitas para
saber en qué punto se quedó una ejecución que se cortó. Mientras queden
funciones sin resolver, el script para con un `NotImplementedError`. La solución
de cada una está en `soluciones/`, y también se puede ejecutar:

```bash
uv run python 04-orquestacion/practicas/soluciones/practica_1_resuelta.py
```