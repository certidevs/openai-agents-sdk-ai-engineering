import asyncio

from llamada import contestar, leer_audio, nueva_llamada


async def main():
    audio, frecuencia = leer_audio("datos/buzon/buzon-1.mp3")
    mediana, minimo, dura = await contestar(
        nueva_llamada(),
        audio,
        frecuencia,
        "respuesta.wav",
        repeticiones=3,
        repetir_flujo=lambda: nueva_llamada(mostrar=False),
    )
    print(f"mediana del primer fragmento: ~{round(mediana)} s; mínimo: ~{round(minimo)} s; audio: {dura:.1f} s en respuesta.wav")


asyncio.run(main())
