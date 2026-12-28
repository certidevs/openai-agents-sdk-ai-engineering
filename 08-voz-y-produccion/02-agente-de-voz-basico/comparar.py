import asyncio

from openai import OpenAI

from llamada import AGENTE, contestar, leer_audio, nueva_llamada

PARA_LEER = """Eres la atención al cliente de Brújula.
Responde de forma completa y ordenada, con apartados en negrita y listas, para que se lea
bien en el chat de la web."""


async def main():
    audio, frecuencia = leer_audio("datos/buzon/buzon-2.mp3")
    cliente = OpenAI()
    for nombre, salida, agente in [
        ("leer", "botas_chat.wav", AGENTE.clone(instructions=PARA_LEER)),
        ("oír", "botas_telefono.wav", AGENTE),
    ]:
        print(f"== instrucciones para {nombre}")
        mediana, minimo, dura = await contestar(
            nueva_llamada(agente),
            audio,
            frecuencia,
            salida,
            repeticiones=3,
            repetir_flujo=lambda agente=agente: nueva_llamada(agente, mostrar=False),
        )
        with open(salida, "rb") as fichero:
            oido = cliente.audio.transcriptions.create(
                model="gpt-transcribe", file=fichero, extra_body={"languages": ["es"]}
            )
        print(f"mediana del primer fragmento: ~{round(mediana)} s; mínimo: ~{round(minimo)} s; audio: {dura:.1f} s")
        print(f"transcripción del audio: {oido.text[:220]}...")


asyncio.run(main())
