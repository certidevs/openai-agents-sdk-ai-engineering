# Chuleta del SDK y de una ejecución

## Montar el agente

| Cosa | Cómo se escribe |
|---|---|
| Un agente | `Agent(name="Devoluciones", instructions=..., model="gpt-6-luna")` |
| Darle herramientas | `tools=[consultar_pedido]`, con la función dentro de la lista |
| Una herramienta | `@tool` encima de una función con tipos y docstring |
| Herramienta con contexto | El primer parámetro es `ctx: RunContextWrapper[TuContexto]` |
| Cambiar una copia | `agente.clone(model=..., instructions=...)` |
| Modelo por defecto | `get_default_model()` y la variable `OPENAI_DEFAULT_MODEL` |

El docstring de la herramienta es la descripción que ve el modelo: escríbela
para quien la va a usar, no para ti.

## Ejecutar

| Caso | Cómo se ejecuta |
|---|---|
| Desde un script | `Runner.run_sync(agente, pregunta)` |
| Desde código asíncrono | `await Runner.run(agente, pregunta)` |
| Viendo el trabajo | `flujo = Runner.run_streamed(agente, pregunta)` y `async for evento in flujo.stream_events()` |
| Limitar llamadas | `Runner.run_sync(agente, pregunta, max_turns=3)` |
| Pasar contexto | `Runner.run_sync(agente, pregunta, context=mi_contexto)` |
| Sin trazas | `RunConfig(tracing_disabled=True)` y se pasa en `run_config=` |
| Forzar el modelo | `RunConfig(model="gpt-6.2-sol")`, manda sobre el del agente |

`run_sync` no se puede llamar dentro de un bucle de eventos ya abierto: usa
`await Runner.run(...)`.

## Leer el resultado

| Campo | Qué es |
|---|---|
| `resultado.final_output` | La respuesta final, ya convertida al tipo de salida |
| `resultado.last_agent` | El agente que cerró la ejecución |
| `resultado.new_items` | Todo lo que pasó, en orden |
| `resultado.raw_responses` | Una entrada por llamada al modelo |
| `resultado.to_input_list()` | La conversación, para encadenar otra ejecución |
| `respuesta.usage.input_tokens` | Tokens de esa llamada; también `output_tokens` |

El tipo de cada elemento se ve con `type(elemento).__name__`: `ToolCallItem` es
la llamada y `ToolCallOutputItem` lo que devolvió la herramienta.

## Comprobar sin gastar

| Cosa | Cómo se escribe |
|---|---|
| Modelo simulado | `ScriptedModel([[assistant_message("texto")]])` |
| Simular una herramienta | `function_call("nombre", {"param": "valor"})` |
| Lo último que recibió | `modelo.last_call` |
| Las instrucciones | `modelo.last_call.system_instructions` |
| El mensaje del usuario | `modelo.last_call.input[-1]["content"]` |
| Las herramientas | `[t.name for t in modelo.last_call.tools]` |
| Cuántas llamadas hubo | `len(modelo.calls)` |

`ScriptedModel` no hace red: sirve para probar el montaje y para las pruebas del
repositorio.