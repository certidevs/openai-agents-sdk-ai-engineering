# Chuleta de orquestación

## Traspasos

| Cosa | Cómo se escribe |
|---|---|
| Dar el turno | `Agent(..., handoffs=[devoluciones])` |
| Con envoltorio | `handoffs=[handoff(devoluciones)]` |
| Decir para qué sirve | `handoff_description="Cambios y devoluciones."` en el agente |
| Pedir un motivo | `handoff(devoluciones, input_type=Motivo)` con un modelo de Pydantic |
| Saber que pasó | `handoff(devoluciones, on_handoff=registrar_motivo)` |
| Recortar el historial | `handoff(devoluciones, input_filter=quitar_nota)` |
| El nombre de la herramienta | `transfer_to_<nombre_en_minusculas>` |
| Quién cerró | `resultado.last_agent.name` |
| El traspaso en el recorrido | `type(elemento).__name__ == "HandoffCallItem"` |

En un traspaso, el especialista habla con el cliente y firma la respuesta. Lo
que recibe es el historial, salvo lo que recorte `input_filter`.

## Agentes como herramientas

| Cosa | Cómo se escribe |
|---|---|
| Convertir un agente | `especialista.as_tool(tool_name=..., tool_description=...)` |
| Declarar la entrada | `parameters=Consulta`, con un modelo de Pydantic |
| Ver también el texto | `include_input_schema=True` |
| Guardar lo que pasó dentro | `custom_output_extractor=guardar` |
| Quién firma | El agente principal: `resultado.last_agent.name` es él |
| Dos a la vez | `ModelSettings(parallel_tool_calls=True)` |

Con `as_tool` el especialista no ve el mensaje del cliente, solo los campos del
contrato. Eso es lo que hay que decidir antes de escribirlo.

## Patrones

| Diseño | Cuándo |
|---|---|
| Un agente con todas las herramientas | Pocas fuentes y pocas reglas: empieza por aquí |
| Un `if` en código que elige el agente | Las rutas se pueden escribir con palabras clave |
| Traspasos | El especialista debe hablar con el cliente y continuar |
| Agentes como herramientas | El agente principal resume y firma |
| Paralelo con `asyncio.gather` | Las tareas no dependen la una de la otra |
| Revisor con rondas | Hay una norma contra la que contrastar un borrador |

Un traspaso cuesta una llamada menos por salto, pero cambia quién responde.
`as_tool` mantiene una sola voz y gasta una llamada por delegado.

## Cortar y medir

| Cosa | Cómo se escribe |
|---|---|
| Límite de saltos | `Runner.run(agente, pregunta, max_turns=5)` |
| Cuando salta | `except MaxTurnsExceeded as error: error.run_data` |
| Lo que hay que medir | `respuesta.usage.input_tokens` y `output_tokens` |
| En paralelo | `await asyncio.gather(*tareas)` con un `asyncio.Semaphore` |