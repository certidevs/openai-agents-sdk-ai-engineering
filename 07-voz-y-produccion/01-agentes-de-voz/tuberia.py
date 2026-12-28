import asyncio
import statistics
import time
import wave

from agents import Agent, ModelSettings, RunHooks, Runner, set_tracing_disabled
from agents.voice import (
    AudioInput,
    STTModelSettings,
    VoicePipeline,
    VoicePipelineConfig,
    VoiceWorkflowBase,
    VoiceWorkflowHelper,
)
from dotenv import load_dotenv
from openai.types.shared import Reasoning

from comun import INSTRUCCIONES, ClienteVerificado, Reloj, consultar_pedido, leer_audio, resumir
from voz_piper import VozPiper

load_dotenv()
set_tracing_disabled(True)

AGENTE = Agent(
    name="Atencion",
    instructions=INSTRUCCIONES,
    model="gpt-6-luna",
    model_settings=ModelSettings(reasoning=Reasoning(effort="low")),
    tools=[consultar_pedido],
)


class Recorrido(RunHooks):
    def __init__(self, reloj):
        self.reloj = reloj

    async def on_tool_start(self, contexto, agente, herramienta):
        self.reloj.anotar(f"{agente.name}: {herramienta.name} {contexto.tool_arguments}")

    async def on_tool_end(self, contexto, agente, herramienta, resultado):
        self.reloj.anotar(resultado)


class Atender(VoiceWorkflowBase):
    def __init__(self, agente, reloj, cliente):
        self.agente, self.reloj, self.cliente = agente, reloj, cliente

    async def run(self, transcripcion):
        self.reloj.anotar(f"transcrito: {resumir(transcripcion)}")
        self.resultado = Runner.run_streamed(
            self.agente, transcripcion, context=self.cliente, hooks=Recorrido(self.reloj)
        )
        async for trozo in VoiceWorkflowHelper.stream_text_from(self.resultado):
            yield trozo


async def muestra(voz, audio, frecuencia, guardar, mostrar):
    reloj = Reloj(mostrar, con_tiempo=False)
    flujo = Atender(AGENTE, reloj, ClienteVerificado("Alba López"))
    tuberia = VoicePipeline(
        workflow=flujo,
        stt_model="gpt-transcribe",
        tts_model=voz,
        config=VoicePipelineConfig(stt_settings=STTModelSettings(language="es")),
    )
    inicio = time.perf_counter()
    resultado = await tuberia.run(AudioInput(buffer=audio, frame_rate=frecuencia))
    salida, primer_audio = [], None
    async for evento in resultado.stream():
        if evento.type == "voice_stream_event_audio":
            if primer_audio is None:
                primer_audio = time.perf_counter() - inicio
                reloj.anotar("primer fragmento de audio recibido")
            salida.append(evento.data.tobytes())
        elif evento.type == "voice_stream_event_error":
            raise evento.error

    if guardar:
        with wave.open("respuesta_tuberia.wav", "wb") as fichero:
            fichero.setnchannels(1)
            fichero.setsampwidth(2)
            fichero.setframerate(voz.frecuencia)
            fichero.writeframes(b"".join(salida))

    uso = flujo.resultado.context_wrapper.usage
    cache = uso.input_tokens_details.cached_tokens
    texto = (uso.input_tokens - cache) * 0.10 + cache * 0.01 + uso.output_tokens * 0.50
    coste = texto / 1e6 + len(audio) / frecuencia / 60 * 0.0045
    return primer_audio, coste, uso.input_tokens, uso.output_tokens


async def main():
    voz = VozPiper()
    audio, frecuencia = leer_audio()
    muestras = []
    for numero in range(3):
        muestras.append(
            await muestra(voz, audio, frecuencia, numero == 2, numero == 0)
        )
    tiempos = [m[0] for m in muestras]
    print(
        f"primer audio: mediana ~{round(statistics.median(tiempos))} s; "
        f"mínimo ~{round(min(tiempos))} s desde el envío del archivo"
    )
    print(
        f"tokens: mediana {round(statistics.median(m[2] for m in muestras))} de entrada "
        f"y {round(statistics.median(m[3] for m in muestras))} de salida"
    )
    coste = statistics.median(m[1] for m in muestras)
    print(f"coste mediano aproximado: ~{coste:.4f} $")


if __name__ == "__main__":
    asyncio.run(main())
