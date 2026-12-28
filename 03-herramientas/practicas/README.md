# Prácticas del módulo 3

Dos prácticas nuevas sobre herramientas. Las dos usan un modelo simulado, así
que no gastan saldo y se pueden ejecutar las veces que haga falta.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Una herramienta con su nombre, su descripción y su contexto |
| `practica_2.py` | Un aviso propio cuando la herramienta falla |

El enunciado está al principio de cada fichero y las comprobaciones, al final.
Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

```bash
uv run python 03-herramientas/practicas/practica_1.py
uv run python 03-herramientas/practicas/practica_2.py
```

En la segunda vas a comparar dos montajes del mismo agente: con tu aviso y sin
él. Mira la diferencia en lo que recibe el modelo, que es lo único que puede
contar. Mientras queden funciones sin resolver, el script para con un
`NotImplementedError`. La solución de cada una está en `soluciones/`, y también
se puede ejecutar:

```bash
uv run python 03-herramientas/practicas/soluciones/practica_1_resuelta.py
```