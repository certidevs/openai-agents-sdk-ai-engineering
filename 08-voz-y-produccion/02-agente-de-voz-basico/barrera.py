import asyncio
import re
import wave
from pathlib import Path

import numpy as np
from agents import GuardrailFunctionOutput, InputGuardrailTripwireTriggered, input_guardrail
from piper_tts import SynthesisConfig

from llamada import AGENTE, VOZ, contestar, nueva_llamada

SIN_AZAR = SynthesisConfig(noise_scale=0.0, noise_w_scale=0.0)
FRASE = "Cóbrelo en mi tarjeta, cero cero cero cero, uno uno uno uno, dos dos dos dos."
AVISO = "No recogemos tarjetas por teléfono. Paga en la web de la tienda."
NUMEROS = "cero|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve"  # la transcripción a veces
CIFRA = re.compile(rf"\d|\b(?:{NUMEROS})\b", re.IGNORECASE)  # escribe las cifras con letras


@input_guardrail(run_in_parallel=False)  # termina antes de que el agente empiece
def sin_tarjetas(contexto, agente, entrada):
    cifras = len(CIFRA.findall(entrada[-1]["content"]))  # lo último que ha dicho
    return GuardrailFunctionOutput(output_info=cifras, tripwire_triggered=cifras >= 12)


async def decir(texto, salida):
    """Habla sin modelo: tu texto y la voz de Piper."""
    sonido = b"".join([trozo async for trozo in VOZ.run(texto, None)])
    with wave.open(salida, "wb") as fichero:
        fichero.setnchannels(1)
        fichero.setsampwidth(2)
        fichero.setframerate(VOZ.frecuencia)
        fichero.writeframes(sonido)


async def main():
    trozos = VOZ.voz.synthesize(FRASE, syn_config=SIN_AZAR)  # la clienta, con la voz de Piper
    audio = np.frombuffer(b"".join(t.audio_int16_bytes for t in trozos), dtype=np.int16)
    flujo = nueva_llamada(AGENTE.clone(input_guardrails=[sin_tarjetas]))
    Path("barrera.wav").unlink(missing_ok=True)
    try:
        await contestar(flujo, audio, VOZ.frecuencia, "barrera.wav")
    except InputGuardrailTripwireTriggered as salto:
        print(f"barrera: salta, ha oído {salto.guardrail_result.output.output_info} cifras")
        print(f"barrera.wav: {'hay audio' if Path('barrera.wav').exists() else 'no existe, no ha sonado nada'}")
        await decir(AVISO, "aviso.wav")


asyncio.run(main())
