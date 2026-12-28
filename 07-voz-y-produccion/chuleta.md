# Chuleta de voz, entornos aislados y coste

## La tubería de voz

| Cosa | Cómo se escribe |
|---|---|
| Instalar lo necesario | `uv add 'openai-agents[voice]' piper-tts soundfile python-dotenv` |
| Descargar una voz | `uv run python -m piper_tts.download_voices es_ES-davefx-medium --download-dir voces` |
| Leer un fichero de audio | `sf.read(ruta, dtype="int16")` de `soundfile` |
| Tu propio modelo de voz | una clase con `agents.voice.TTSModel` |
| Lo que pide esa clase | `model_name` y `async def run(self, texto, settings)` con `yield` de bytes |
| La frecuencia | `self.voz.config.sample_rate`, y esa misma al escribir el `.wav` |
| Montar la tubería | `VoicePipeline(workflow=..., stt_model="gpt-transcribe", tts_model=..., config=...)` |
| Mandar la grabación entera | `AudioInput(buffer=audio, frame_rate=frecuencia)` |
| Mandar trozos mientras habla | `StreamedAudioInput` |
| Idioma de la transcripción | `VoicePipelineConfig(stt_settings=STTModelSettings(language="es"))` |
| Recorrer la respuesta | `async for evento in resultado.stream()` |
| Los tres eventos | `voice_stream_event_audio`, `..._lifecycle`, `..._error` |
| El audio de un evento | `evento.data.tobytes()` |
| El flujo a mano | `VoiceWorkflowBase` con `async def run(self, transcripcion)` |
| Sacar el texto del agente | `VoiceWorkflowHelper.stream_text_from(resultado)` |
| Una llamada con contexto | `SingleAgentVoiceWorkflow(agente, callbacks=..., context=...)` |
| Escuchar la transcripción | una subclase de `SingleAgentWorkflowCallbacks` con `on_run` |
| Guardar un `.wav` | `wave.open`, `setnchannels(1)`, `setsampwidth(2)`, `setframerate(...)` |

## El agente en tiempo real

| Cosa | Cómo se escribe |
|---|---|
| El agente | `RealtimeAgent(name=..., instructions=..., tools=[...])` |
| La conexión | `RealtimeRunner(AGENTE, config=CONFIG)` y `async with await runner.run(context=...) as sesion` |
| El modelo | `CONFIG["model_settings"]["model_name"]` |
| El formato del audio | `{"format": "pcm16"}` en la entrada y en la salida |
| La voz que suena | `"output": {"format": "pcm16", "voice": "marin"}` |
| El final del turno | `"turn_detection": {"type": "semantic_vad", "create_response": True}` |
| Enviar audio | `await sesion.send_audio(PCM)` en trozos, con una pausa entre ellos |
| Los eventos | `audio`, `tool_start`, `tool_end`, `error`, `raw_model_event` |
| Lo que entiende el modelo | se ve en `raw_model_event` con `input_audio_transcription_completed` |
| Lo que recibe la herramienta | en `tool_start`, `evento.arguments`: puede no coincidir con la transcripción |
| Parar al interrumpir | el reproductor tiene que parar al recibir `audio_interrupted` |

## Entornos aislados

| Cosa | Cómo se escribe |
|---|---|
| Instalar el cliente | `uv add 'openai-agents[docker]'` |
| El cliente | `DockerSandboxClient(docker.from_env())` |
| Un contenedor sin red | `DockerSandboxClientOptions(image="python:3.14-slim", network_mode="none")` |
| El cliente de tu equipo | `UnixLocalSandboxClient()`: no es una frontera de seguridad |
| Abrir el entorno | `sesion = await CLIENTE.create(options=..., manifest=..., snapshot=...)` |
| Lo que hay dentro al empezar | `Manifest(entries={"tienda": LocalDir(src=Path("tienda"))})` |
| Guardar una copia | `snapshot=LocalSnapshotSpec(base_path=Path("copias"))` |
| El agente | `SandboxAgent(name=..., model=..., capabilities=[Filesystem(), Shell()])` |
| Usarlo | `RunConfig(sandbox=SandboxRunConfig(session=sesion))` |
| Qué capacidades hay sin decirlo | `Capabilities.default()`: `Filesystem`, `Shell` y compactación |
| Pedir aprobación por orden | `Shell(configure_tools=lambda h: setattr(h.exec_command, "needs_approval", True))` |
| Leer y escribir ficheros | `await sesion.read(RUTA)` y las órdenes de `Shell()` |
| Ejecutar una orden | `r = await sesion.exec(orden, timeout=30)`, con `r.exit_code`, `r.stdout`, `r.stderr` |
| Guardar el entorno | `CLIENTE.serialize_session_state(sesion.state)` |
| Reanudar mañana | `CLIENTE.resume(CLIENTE.deserialize_session_state(estado))` |
| Cerrarlo | `await CLIENTE.delete(sesion)` |

## Coste, caché y límites

| Cosa | Cómo se escribe |
|---|---|
| El uso de una ejecución | `resultado.context_wrapper.usage` |
| Turnos, entrada y salida | `uso.requests`, `uso.input_tokens`, `uso.output_tokens` |
| La caché | `uso.input_tokens_details.cached_tokens` y `.cache_write_tokens` |
| Llamada a llamada | `uso.request_usage_entries`, con `input_tokens` en cada una |
| Medir los segundos | `time.perf_counter()` antes y después de `Runner.run` |
| Una clave de caché estable | `ModelSettings(extra_args={"prompt_cache_key": "tienda-normas"})` |
| Cambiar lo que se manda | `RunConfig(call_model_input_filter=...)`, con `CallModelData` y `ModelInputData` |
| Cortar antes de pagar | `RunHooks.on_llm_start(self, context, agent, system_prompt, input_items)` |
| Lo gastado hasta ahora | `context.usage.total_tokens` |
| Que no se cuele un bucle | `max_turns=6` en `Runner.run` |
| Abandonar una llamada muda | `ModelSettings(timeout=30)` |
| Una herramienta que tarda | `@tool(timeout=10)`, solo en funciones `async` |
| Ver la respuesta según se escribe | `Runner.run_streamed` |
| Guardar el registro | una línea de JSON por ejecución en `uso.jsonl` |

Tres detalles que se pagan: lo que devuelve una herramienta vuelve a viajar en la llamada
siguiente, las instrucciones van enteras en cada llamada, y `SessionSettings(limit=n)`
cuenta elementos y no turnos.
