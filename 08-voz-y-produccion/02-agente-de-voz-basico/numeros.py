import asyncio

import numpy as np
from piper_tts import SynthesisConfig

from llamada import VOZ, contestar, nueva_llamada

SIN_AZAR = SynthesisConfig(noise_scale=0.0, noise_w_scale=0.0)  # la voz sale siempre igual
TURNOS = [
    "Hola, mi pedido es el cinco mil seiscientos veintiséis seis. ¿Cuándo llega?",
    "Cinco, seis, dos, dos, seis.",
    "Perdón, repito. Cinco, seis, dos, seis, seis.",
]


def dictar(frase):
    """Hace de la clienta: convierte la frase en audio con la voz de Piper."""
    trozos = VOZ.voz.synthesize(frase, syn_config=SIN_AZAR)
    return np.frombuffer(b"".join(t.audio_int16_bytes for t in trozos), dtype=np.int16)


async def main():
    flujo = nueva_llamada()  # una sola llamada: conserva lo dicho en cada turno
    for numero, frase in enumerate(TURNOS, 1):
        print(f"== turno {numero}, dice: {frase}")
        await contestar(flujo, dictar(frase), VOZ.frecuencia, f"turno_{numero}.wav")


asyncio.run(main())
