import argparse
import asyncio
import statistics
import time
import wave

import numpy as np
from agents.realtime import RealtimeAgent, RealtimeRunner
from dotenv import load_dotenv
from scipy.signal import resample_poly

from comun import INSTRUCCIONES, ClienteVerificado, Reloj, consultar_pedido, leer_audio, resumir

load_dotenv()

AGENTE = RealtimeAgent(name="Atencion", instructions=INSTRUCCIONES, tools=[consultar_pedido])
CONFIG = {
    "tracing_disabled": True,
    "model_settings": {
        "model_name": "gpt-realtime-2.1-mini",
        "audio": {
            "input": {
                "format": "pcm16",
                "transcription": {"model": "gpt-transcribe"},
                "turn_detection": {"type": "semantic_vad", "create_response": True},
            },
            "output": {"format": "pcm16", "voice": "marin"},
        },
    },
}


def a_24k(audio):
    """La conexión pide 24.000 muestras por segundo y el fichero trae 22.050."""
    nuevo = resample_poly(audio.astype(float), 160, 147)
    return np.clip(nuevo, -32768, 32767).astype("<i2").tobytes()


async def enviar(sesion, pcm, reloj):
    """Manda la grabación a ritmo de conversación y después seis segundos de silencio."""
    todo = pcm + bytes(48000 * 6)
    for i in range(0, len(todo), 4800):
        await sesion.send_audio(todo[i : i + 4800])
        await asyncio.sleep(0.1)
    reloj.anotar("se ha enviado el silencio final")


def dolares(uso):
    """Precio de una respuesta: audio y texto de gpt-realtime-2.1-mini, por millón de tokens."""
    entra, sale = uso.input_tokens_details, uso.output_tokens_details
    cache = entra.cached_tokens_details
    return (
        (entra.text_tokens - cache.text_tokens) * 0.60
        + cache.text_tokens * 0.06
        + (entra.audio_tokens - cache.audio_tokens) * 10
        + cache.audio_tokens * 0.30
        + sale.text_tokens * 2.40
        + sale.audio_tokens * 20
    ) / 1e6


async def muestra(audio, frecuencia, pcm, guardar, mostrar):
    salida, dicho, coste = bytearray(), [], 0.0
    entran = salen = 0
    consultado = contestando = False
    avisos = set()
    primero = con_pedido = None
    runner = RealtimeRunner(AGENTE, config=CONFIG)
    async with await runner.run(context=ClienteVerificado("Alba López")) as sesion:
        reloj = Reloj(mostrar, con_tiempo=False)
        reloj.cero += len(pcm) / 48000  # el cero: cuando Alba termina de hablar
        envio = asyncio.create_task(enviar(sesion, pcm, reloj))
        async with asyncio.timeout(60):
            async for evento in sesion:
                if evento.type == "audio":
                    aviso = "primer audio con el pedido" if contestando else "primer audio"
                    if aviso not in avisos:
                        avisos.add(aviso)
                        transcurrido = time.perf_counter() - reloj.cero
                        reloj.anotar(aviso)
                        if contestando:
                            con_pedido = transcurrido
                        else:
                            primero = transcurrido
                    salida.extend(evento.audio.data)
                elif evento.type == "tool_start":
                    reloj.anotar(f"{evento.agent.name}: {evento.tool.name} {evento.arguments}")
                elif evento.type == "tool_end":
                    reloj.anotar(evento.output)
                    consultado = True
                elif evento.type == "error":
                    reloj.anotar(f"error: {evento.error}")
                elif evento.type == "raw_model_event":
                    dato = evento.data
                    if dato.type == "input_audio_transcription_completed":
                        reloj.anotar(f"transcrito: {resumir(dato.transcript)}")
                    elif dato.type == "transcript_delta":
                        dicho.append(dato.delta)
                    elif dato.type == "turn_started":
                        contestando = consultado  # esta respuesta ya conoce el pedido
                    elif dato.type == "turn_ended":
                        if dicho:
                            reloj.anotar(f"dicho: {''.join(dicho)}")
                            dicho.clear()
                        if contestando:
                            break
                    elif dato.type == "usage":
                        entran += dato.input_tokens_details.audio_tokens
                        salen += dato.output_tokens_details.audio_tokens
                        coste += dolares(dato)
        await envio

    if guardar:
        with wave.open("respuesta_tiempo_real.wav", "wb") as fichero:
            fichero.setnchannels(1)
            fichero.setsampwidth(2)
            fichero.setframerate(24000)
            fichero.writeframes(bytes(salida))
    coste += len(audio) / frecuencia / 60 * 0.0045  # la transcripción de lo que entra
    return primero, con_pedido, coste, entran, salen


async def main(repeticiones=3):
    audio, frecuencia = leer_audio()
    pcm = a_24k(audio)
    muestras = []
    for numero in range(repeticiones):
        muestras.append(
            await muestra(
                audio, frecuencia, pcm, numero == repeticiones - 1,
                numero == 0,
            )
        )
    if repeticiones > 1:
        primeros = [m[0] for m in muestras if m[0] is not None]
        con_pedido = [m[1] for m in muestras if m[1] is not None]
        print(
            f"primer audio: mediana ~{round(statistics.median(primeros))} s; "
            f"mínimo ~{round(min(primeros))} s desde el final de la grabación"
        )
        print(
            f"audio con el pedido: mediana ~{round(statistics.median(con_pedido))} s; "
            f"mínimo ~{round(min(con_pedido))} s"
        )
        print(
            f"tokens de audio: mediana {round(statistics.median(m[3] for m in muestras))} "
            f"de entrada y {round(statistics.median(m[4] for m in muestras))} de salida"
        )
        coste = statistics.median(m[2] for m in muestras)
        print(f"coste mediano aproximado: ~{coste:.2f} $")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--muestras", type=int, default=3)
    cantidad = parser.parse_args().muestras
    if cantidad < 1:
        parser.error("--muestras tiene que ser al menos 1")
    asyncio.run(main(cantidad))
