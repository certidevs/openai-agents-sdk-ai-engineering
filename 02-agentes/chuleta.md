# Chuleta de instrucciones, modelos y salida

## Instrucciones y contexto

| Cosa | Cómo se escribe |
|---|---|
| Instrucciones fijas | `instructions="Responde en español."` |
| Instrucciones calculadas | `instructions=lambda ctx, agente: ...` o una función con esos dos argumentos |
| Declarar el contexto | Anota el agente con su tipo, `Agent[TuContexto]`, y sigue con `name=...` e `instructions=...` |
| Pasar el contexto | `Runner.run_sync(agente, pregunta, context=mi_contexto)` |
| Leerlo en una herramienta | `ctx: RunContextWrapper[TuContexto]` y `ctx.context` |
| Leerlo en las instrucciones | El primer argumento de la función de instrucciones |

El contexto vive en tu proceso. Lo que llega al modelo es solo el texto que tú
escribes con él, así que el correo o el DNI solo entran si los pones tú.

## Ajustes del modelo

| Cosa | Cómo se escribe |
|---|---|
| Modelo del agente | `model="gpt-6-luna"` |
| Modelo de la ejecución | `RunConfig(model="gpt-6.2-sol")`, manda sobre el del agente |
| Modelo por defecto | `OPENAI_DEFAULT_MODEL` y `get_default_model()` |
| Esfuerzo de razonamiento | `ModelSettings(reasoning=Reasoning(effort="low"))` |
| Tiempo máximo | `ModelSettings(timeout=30)` |
| Tokens de salida | `ModelSettings(max_tokens=2600)` |
| Reintentos | `ModelSettings(retry=ModelRetrySettings(max_retries=2, policy=retry_policies.network_error()))` |
| Herramientas a la vez | `ModelSettings(parallel_tool_calls=False)` |

## Salida estructurada

| Cosa | Cómo se escribe |
|---|---|
| El contrato | Una clase de `pydantic.BaseModel` con tipos y `Field` |
| Valores permitidos | `Literal["alta", "normal"]` |
| Opcional y ausente | `pedido_id: int \| None = Field(description="...")` |
| Ponerlo en el agente | `Agent(..., output_type=Incidencia)` |
| La respuesta | `resultado.final_output` ya es un objeto, no un texto |
| Varias filas | Un modelo con una lista: `resultados: list[Incidencia]` |
| Salida que no encaja | Salta `ModelBehaviorError` |

La descripción de cada campo viaja al modelo y cambia lo que devuelve. Escríbela
como una instrucción, no como un comentario.

## Flujo

| Cosa | Cómo se escribe |
|---|---|
| Empezar el flujo | `flujo = Runner.run_streamed(agente, pregunta)` |
| Recorrer eventos | `async for evento in flujo.stream_events()` |
| Cambio de agente | `evento.type == "agent_updated_stream_event"`, `evento.new_agent.name` |
| Una herramienta | `evento.type == "run_item_stream_event"` y `evento.name` en `tool_called` o `tool_output` |
| Texto que llega | `evento.type == "raw_response_event"` y `isinstance(evento.data, ResponseTextDeltaEvent)` |
| El trozo de texto | `evento.data.delta` |
| Cortar la ejecución | `flujo.cancel()` y seguir leyendo lo que ya llegó |
| La respuesta entera | `flujo.final_output`, después de consumir los eventos |

Antes de consumir los eventos, `final_output` es `None`: leerla pronto da un
`AttributeError`, no un dato.