import asyncio

from agents.voice import TTSModel
from piper_tts import PiperVoice


class VozPiper(TTSModel):
    def __init__(self, ruta="voces/es_ES-davefx-medium.onnx"):
        self.voz = PiperVoice.load(ruta)
        self.frecuencia = self.voz.config.sample_rate

    @property
    def model_name(self):
        return "piper-davefx"

    async def run(self, texto, settings):
        print(f"         va a sonar: {texto}")
        trozos = await asyncio.to_thread(lambda: list(self.voz.synthesize(texto)))
        for trozo in trozos:
            yield trozo.audio_int16_bytes
