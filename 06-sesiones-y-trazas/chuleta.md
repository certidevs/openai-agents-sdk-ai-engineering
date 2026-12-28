# Chuleta de sesiones, trazas y evaluación

## Sesiones

| Cosa | Cómo se escribe |
|---|---|
| Crear una sesión | `SQLiteSession("chat-101", "conversaciones.db")` |
| Usarla | `await Runner.run(agente, mensaje, session=sesion)` |
| Leer el historial | `await sesion.get_items()` |
| Limitar lo que se recupera | `RunConfig(session_settings=SessionSettings(limit=6))` |
| Limitar solo en un turno | Lo de arriba, en el `RunConfig` de esa ejecución |
| Recortar por turnos enteros | `RunConfig(session_input_callback=...)` |
| Quitar el último elemento | `elemento = await sesion.pop_item()` |
| Quitar el turno entero | Quitar elementos hasta llegar al `role == "user"` |
| Borrar una conversación | `await sesion.clear_session()` |
| En varios servidores | `RedisSession`, `SQLAlchemySession` de `agents.extensions.memory` |
| Que lo guarde OpenAI | `OpenAIConversationsSession` |

Dos detalles que se pagan: cada turno vuelve a enviar lo guardado, y el límite
cuenta elementos y no turnos, así que puede partir un turno por la mitad. Y el
identificador decide el historial, no el objeto: dos `SQLiteSession` con el mismo
identificador y el mismo fichero comparten conversación.

## Reanudar una ejecución pausada

| Cosa | Cómo se escribe |
|---|---|
| La pausa | `estado = resultado.to_state()` |
| Aprobar | `estado.approve(resultado.interruptions[0])` |
| Reanudar | `await Runner.run(agente, estado, session=la_misma, ...)` |
| Desde un texto | `estado = await RunState.from_string(agente, texto)` |

Pasar una sesión nueva deja la llamada en un historial y su resultado en otro.

## Trazas

| Cosa | Cómo se escribe |
|---|---|
| Leer la ejecución | una clase con `TracingProcessor` y sus seis métodos |
| Sumarla al envío | `add_trace_processor(procesador)` |
| Sustituir el envío | `set_trace_processors([procesador])` |
| Lo que se envía | `span.export()` y `trace.export()` |
| La entrada del modelo | `span.span_data.input` |
| El padre de un tramo | `registro["parent_id"]` frente a `registro["id"]` |
| Nombrar y agrupar | `RunConfig(workflow_name=..., group_id=...)` |
| Quitar datos del cliente | `RunConfig(trace_include_sensitive_data=False)` |
| Lo mismo en todo el servidor | `OPENAI_AGENTS_TRACE_INCLUDE_SENSITIVE_DATA=0` |
| No registrar nada | `set_tracing_disabled(True)` |
| Vaciar la cola ya | `flush_traces()` |
| Un exportador de pega | `BatchTraceProcessor(exportador, schedule_delay=...)` |

El árbol se dibuja ordenando por `started_at` y buscando los tramos cuyo
`parent_id` es el `id` del padre. Los tramos `task` y `turn` salen con tipo
`custom`.

## Depurar

| Cosa | Cómo se escribe |
|---|---|
| Guardar los tramos | una lista en `on_span_end` |
| Ir en orden | `sorted(lista, key=lambda t: t.started_at)` |
| Las instrucciones recibidas | `datos.response.instructions` |
| Lo que decidió | `datos.response.output`, con `paso.type` |
| Lo que entró y salió | `datos.input` y `datos.output` en un tramo `function` |
| Fijar el caso como prueba | `ScriptedModel` y `guion.last_call.input[-1]["output"]` |
| Repetir antes de tocar nada | varias ejecuciones de la misma pregunta |

Cambia una sola cosa y repite: si el dato de la herramienta no coincide con la
fuente, retocar las instrucciones no lo arregla.

## Evaluar

| Cosa | Cómo se escribe |
|---|---|
| Un caso | pregunta, herramientas esperadas, datos que deben salir y datos prohibidos |
| Las herramientas usadas | `paso.tool_name` de los `ToolCallItem` de `new_items` |
| Comparar textos sin tildes | `unicodedata.normalize("NFKD", texto)` y quitar signos |
| Dos versiones | dos agentes con las mismas herramientas y una frase de diferencia |
| Repeticiones | tres o más por caso: una respuesta no dice nada |
| Forzar la forma de la salida | `Agent(output_type=...)` |
| Probar sin modelo | `ScriptedModel` y `guion.assert_complete()` |
| El coste | tokens de entrada y de salida por la tarifa de cada modelo |

Un revisor necesita delante las mismas fuentes que el agente, o rechaza respuestas
correctas. Y lee sus rechazos antes de darle la razón.