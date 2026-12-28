# Módulo 2. Agentes

Instrucciones que cambian con el caso, ajustes de modelo medidos y una salida
que tu aplicación puede usar.

| Lección | Carpeta |
|---|---|
| Instrucciones y contexto de ejecución | [`01-instrucciones`](01-instrucciones/) |
| Modelos y ajustes | [`02-modelos`](02-modelos/) |
| Salida estructurada | [`03-salida-estructurada`](03-salida-estructurada/) |
| Respuesta en flujo y eventos | [`04-respuesta-en-flujo`](04-respuesta-en-flujo/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`. Las carpetas que llaman a un modelo llevan
su copia de `ajustes.py`, igual que el proyecto de cada lección en el curso.

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): contexto, ajustes del modelo, salida estructurada y
  eventos de flujo, en tabla.
- [`plantillas/`](plantillas/): [`evaluador.py`](plantillas/evaluador.py), un
  evaluador de clasificaciones con su informe, y sus pruebas en
  [`../tests`](../tests).
- [`practicas/`](practicas/): dos prácticas nuevas para rellenar, con su solución
  en `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).

## Lo que gasta saldo

Estos ficheros hacen llamadas de verdad y no se pueden ejecutar sin clave:

| Fichero | Qué hace | Más o menos |
|---|---|---|
| `02-modelos/comparar_modelos.py` | Los cuarenta mensajes por tres modelos, tres pasadas cada uno | Entre 5 y 50 céntimos, según el modelo grande |
| `02-modelos/ajustar_modelos.py` | Dos tareas, tres pasadas cada una | Menos de un céntimo |
| `02-modelos/seleccionar_modelo.py` | Una pregunta | Fracción de céntimo |
| `03-salida-estructurada/ejecutar_lote.py` | Diez mensajes clasificados | Un céntimo o menos |
| `03-salida-estructurada/probar_limites.py` | Tres casos difíciles | Menos de un céntimo |
| `04-respuesta-en-flujo/flujo.py` | Seis ejecuciones para comparar tiempos | Un céntimo o menos |
| `04-respuesta-en-flujo/cancelar_flujo.py` | Una ejecución larga, cortada a los 120 caracteres | Menos de un céntimo |

El resto de ficheros de este módulo usan `ScriptedModel` y no gastan nada.