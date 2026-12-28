# Prácticas del módulo 8

Tres prácticas nuevas sobre lo que se paga y sobre lo que hay que controlar antes de
abrir un agente. Ninguna llama a la API: las fichas y las respuestas están escritas a
mano, y donde hace falta un modelo se usa `ScriptedModel`.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Cuánto costó cada día y cuándo pasó del tope |
| `practica_2.py` | El texto del chat, listo para sonar |
| `practica_3.py` | Que el modelo no vea los datos de otra persona |

El enunciado está al principio de cada fichero y las comprobaciones, al final. Rellena
las funciones donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

```bash
uv run python 08-voz-y-produccion/practicas/practica_1.py
uv run python 08-voz-y-produccion/practicas/practica_2.py
uv run python 08-voz-y-produccion/practicas/practica_3.py
```

La comprobación que más importa es la que dice que algo NO pasó: el día que no pasa del
tope, el trozo que no se pasa de largo y el nombre que no llega al modelo. La solución
de cada una está en `soluciones/`, y también se puede ejecutar:

```bash
uv run python 08-voz-y-produccion/practicas/soluciones/practica_1_resuelta.py
```
