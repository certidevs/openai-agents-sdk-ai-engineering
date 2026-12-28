import asyncio

import numpy as np
from agents.testing import ScriptedModel, assistant_message, function_call
from agents.voice import AudioInput, VoicePipeline
from agents.voice.testing import ScriptedSTTModel, ScriptedTTSModel, TTSResult, pcm16_samples

from comun import ClienteVerificado, Reloj
from tuberia import AGENTE, Atender


class SinReloj(Reloj):
    def anotar(self, que):
        pass  # aquí los tiempos no cuentan


async def atender(numero):
    """Alba dicta un número: devuelve lo que la herramienta entrega al modelo."""
    modelo = ScriptedModel(
        [
            [function_call("consultar_pedido", {"numero": numero}, call_id="c1")],
            [assistant_message("Se lo miro.")],
        ]
    )
    flujo = Atender(AGENTE.clone(model=modelo), SinReloj(), ClienteVerificado("Alba López"))
    tuberia = VoicePipeline(
        workflow=flujo,
        stt_model=ScriptedSTTModel([f"Mi pedido es el {numero}."]),
        tts_model=ScriptedTTSModel([TTSResult([pcm16_samples([0] * 2400)])]),
    )
    resultado = await tuberia.run(AudioInput(buffer=np.zeros(2400, dtype=np.int16)))
    async for _ in resultado.stream():
        pass
    devuelto = modelo.last_call.input[-1]["output"]
    print(f"pide el {numero}: {devuelto}")
    return devuelto


async def main():
    assert "Preparando" in await atender("56266"), "Alba no ha recibido su propio pedido"
    ajeno = await atender("56226")  # es de Sofía García
    assert "no está a nombre" in ajeno, f"Se han dado datos de otra persona: {ajeno}"
    print("Correcto: Alba oye su pedido y no el de otra persona.")


asyncio.run(main())
