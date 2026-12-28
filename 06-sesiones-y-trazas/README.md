# Módulo 6. Sesiones y trazas

Que el agente se acuerde de la conversación y que puedas ver por dentro lo que
hace: qué se guarda, cuánto cuesta acuerdarse, qué viaja en la traza, dónde se
tuerce una respuesta y si un cambio la mejora.

| Lección | Carpeta |
|---|---|
| Sesiones: memoria de la conversación | [`01-sesiones`](01-sesiones/) |
| Conversaciones largas: resumir en vez de olvidar | [`02-conversaciones-largas`](02-conversaciones-largas/) |
| Trazas: seguir cada paso de una ejecución | [`03-trazas`](03-trazas/) |
| Depurar un agente con sus trazas | [`04-depurar`](04-depurar/) |
| Evaluar el comportamiento de un agente | [`05-evaluar`](05-evaluar/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`. La lección se trabaja en un cuaderno; aquí
el mismo código está en scripts, que se pueden ejecutar de una sentada.

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): sesiones, trazas y evaluación, en tabla.
- [`plantillas/`](plantillas/): [`memoria.py`](plantillas/memoria.py), un
  almacén de conversaciones con identificador por chat, recorte por turnos y
  borrado, y [`informe_casos.py`](plantillas/informe_casos.py), un evaluador de
  casos con su informe. Los dos llevan sus pruebas en [`../tests`](../tests).
- [`practicas/`](practicas/): tres prácticas nuevas para rellenar, con su
  solución en `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).

## Cambia una sola cosa

En este módulo lo que se mide es lo que el agente no te cuenta: cuántos tokens
lleva un turno, qué datos del cliente viajan en una traza, cuántas respuestas de
cien pasan un caso. La regla que repite la lección es cambiar una sola cosa y
repetir: arreglar la herramienta y no las instrucciones, o la frase nueva y nada
más que la frase nueva.