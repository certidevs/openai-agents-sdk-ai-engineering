import csv
import statistics
import time
import wave
from dataclasses import dataclass
from pathlib import Path

import soundfile as sf
from agents import Agent, ModelSettings, RunContextWrapper, set_tracing_disabled
from agents.decorators import tool
from agents.voice import (
    AudioInput,
    STTModelSettings,
    SingleAgentVoiceWorkflow,
    SingleAgentWorkflowCallbacks,
    VoicePipeline,
    VoicePipelineConfig,
)
from dotenv import load_dotenv
from openai.types.shared import Reasoning

from voz_piper import VozPiper

load_dotenv()
set_tracing_disabled(True)
VOZ = VozPiper()

PARA_OIR = """Eres la atención al cliente de Brújula. Para esta práctica, toma el viernes
2 de enero de 2026 como fecha de referencia.
Contesta el mensaje del buzón como si devolvieras la llamada. Dos o tres frases cortas,
sin listas ni símbolos y sin prometer fechas ni gestiones.
Si pregunta por cambios, responde según la política. Si pregunta por un pedido, consulta
el número. Si no existe o pertenece a otra persona, pídele que lo repita cifra a cifra."""


@dataclass
class Llamada:
    cliente_verificado: str  # la aplicación lo confirma antes de abrir el acceso


@tool
def consultar_pedido(llamada: RunContextWrapper[Llamada], numero: str) -> str:
    """Consulta un pedido de quien llama. El número, solo con cifras."""
    cifras = "".join(c for c in numero if c.isdigit())
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        pedidos = {f["pedido_id"]: f for f in csv.DictReader(fichero)}
    pedido = pedidos.get(cifras)
    if pedido is None:
        respuesta = f"No existe el pedido {cifras}."
    elif pedido["cliente"] != llamada.context.cliente_verificado:
        respuesta = f"El pedido {cifras} no está a nombre de quien llama."
    else:
        respuesta = f"Pedido {cifras}: {pedido['estado']}, comprado el {pedido['fecha']}."
    print(f"         consultar_pedido({cifras}) -> {respuesta}")
    return respuesta


@tool
def politica_devoluciones() -> str:
    """Normas de la tienda sobre devoluciones y cambios de talla."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


AGENTE = Agent(
    name="Telefono",
    instructions=PARA_OIR,
    model="gpt-6-luna",
    model_settings=ModelSettings(reasoning=Reasoning(effort="low")),
    tools=[consultar_pedido, politica_devoluciones],
)


class Oido(SingleAgentWorkflowCallbacks):
    def __init__(self, mostrar=True):
        self.mostrar = mostrar

    def on_run(self, workflow, transcription):
        if self.mostrar:
            print(f"oigo: {transcription}")


def nueva_llamada(agente=AGENTE, cliente_verificado="Alba López", mostrar=True):
    return SingleAgentVoiceWorkflow(
        agente, callbacks=Oido(mostrar), context=Llamada(cliente_verificado)
    )


def leer_audio(ruta):
    return sf.read(ruta, dtype="int16")


async def contestar(flujo, audio, frecuencia, salida, repeticiones=1, repetir_flujo=None):
    """Guarda una respuesta y devuelve la mediana, el mínimo y la duración del audio."""
    if repeticiones > 1 and repetir_flujo is None:
        raise ValueError("crea un flujo nuevo para cada repetición")
    latencias, duracion = [], 0
    for numero in range(repeticiones):
        actual = flujo if numero == 0 else repetir_flujo()
        tuberia = VoicePipeline(
            workflow=actual,
            stt_model="gpt-transcribe",
            tts_model=VOZ,
            config=VoicePipelineConfig(
                tracing_disabled=True, stt_settings=STTModelSettings(language="es")
            ),
        )
        inicio = time.perf_counter()
        resultado = await tuberia.run(AudioInput(buffer=audio, frame_rate=frecuencia))
        primero, trozos = None, []
        async for evento in resultado.stream():
            if evento.type == "voice_stream_event_audio":
                if primero is None:
                    primero = time.perf_counter() - inicio
                trozos.append(evento.data.tobytes())
            elif evento.type == "voice_stream_event_lifecycle" and numero == 0:
                print(f"         evento {evento.event}")
            elif evento.type == "voice_stream_event_error":
                raise evento.error
        latencias.append(primero)
        sonido = b"".join(trozos)
        duracion = len(sonido) / 2 / VOZ.frecuencia
        if numero == repeticiones - 1:
            with wave.open(salida, "wb") as fichero:
                fichero.setnchannels(1)
                fichero.setsampwidth(2)
                fichero.setframerate(VOZ.frecuencia)
                fichero.writeframes(sonido)
    return statistics.median(latencias), min(latencias), duracion
