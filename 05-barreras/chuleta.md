# Chuleta de barreras y errores

## Barreras de entrada y de salida

| Cosa | Cómo se escribe |
|---|---|
| Una barrera de entrada | `@input_guardrail` sobre una función asíncrona o no |
| Una barrera de salida | `@output_guardrail` |
| Lo que devuelve | `GuardrailFunctionOutput(output_info=..., tripwire_triggered=...)` |
| Ponerlas en el agente | `input_guardrails=[...]` y `output_guardrails=[...]` |
| Que salte una de entrada | `InputGuardrailTripwireTriggered` |
| Que salte una de salida | `OutputGuardrailTripwireTriggered` |
| Lo que decidió | `error.guardrail_result.output.output_info` |
| Ir en paralelo | `@input_guardrail(run_in_parallel=True)` |

Si la barrera de entrada va en paralelo, el agente puede haber empezado a
trabajar cuando salta. La de código no cuesta nada; la de modelo, una llamada por mensaje.

## Barreras en las herramientas

| Cosa | Cómo se escribe |
|---|---|
| Una barrera de entrada | `@tool_input_guardrail` |
| Una barrera de salida | `@tool_output_guardrail` |
| Ponerlas en la herramienta | `@tool(tool_input_guardrails=[...], tool_output_guardrails=[...])` |
| Permitir y seguir | `ToolGuardrailFunctionOutput.allow()` |
| Cambiar el contenido | `ToolGuardrailFunctionOutput.reject_content(texto)` |
| Parar la ejecución | `ToolGuardrailFunctionOutput.raise_exception(output_info=...)` |
| Los argumentos de la llamada | `json.loads(datos.context.tool_arguments)` |
| Lo que devolvió | `datos.output` |

`reject_content` deja que el modelo siga y le explica qué pasó;
`raise_exception` corta todo. Para datos que no deben salir, tapa el contenido
en vez de bloquear la llamada.

## Aprobación humana

| Cosa | Cómo se escribe |
|---|---|
| Marcar la herramienta | `@tool(needs_approval=True)` |
| Solo a partir de un importe | `needs_approval=solo_si_supera_100` |
| Ver qué se pidió | `resultado.interruptions` |
| El nombre y los datos | `item.tool_name` y `item.arguments` |
| Guardar la pausa | `Path("pausa.txt").write_text(resultado.to_state().to_string())` |
| Recuperarla | `estado = await RunState.from_string(agente, texto)` |
| Aprobar | `estado.approve(item)` |
| Rechazar con motivo | `estado.reject(item, rejection_message="...")` |
| Seguir | `await Runner.run(agente, estado)` |

Una instrucción no es un control: lo que para una ejecución es el
`needs_approval`, no el texto de las instrucciones.

## Errores y límites

| Fallo | Excepción |
|---|---|
| Se agotaron los turnos | `MaxTurnsExceeded` |
| La herramienta lanzó una excepción | Sube si se montó con `failure_error_function=None` |
| La herramienta tardó de más | `ToolTimeoutError`, con `timeout_behavior="raise_exception"` |
| El modelo tardó de más | `ModelTimeoutError` |
| La salida no encaja con el tipo | `ModelBehaviorError` |
| Saltó una barrera | `InputGuardrailTripwireTriggered` u `OutputGuardrailTripwireTriggered` |

| Cosa | Cómo se escribe |
|---|---|
| Tiempo del modelo | `ModelSettings(timeout=15.0)` |
| Reintentos | `ModelSettings(retry=ModelRetrySettings(max_retries=2, policy=...))` |
| Qué se reintenta | `retry_policies.any(network_error(), http_status([429, 500]))` |
| Tiempo de la herramienta | `@tool(timeout=0.05)` |
| Qué hacer con el fallo | `error_handlers={"max_turns": mi_manejador}` |
| Una respuesta de reserva | `RunErrorHandlerResult(final_output=..., include_in_history=False)` |
| Lo que había cuando saltó | `error.run_data` |