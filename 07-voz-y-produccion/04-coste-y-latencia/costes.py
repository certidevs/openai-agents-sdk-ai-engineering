import asyncio
import statistics

from agents import RunConfig, SessionSettings
from dotenv import load_dotenv

from conversacion import (
    PREGUNTA,
    agente,
    buscar_pedidos,
    conversacion_larga,
    pedidos_de,
)
from registro import ejecutar

load_dotenv()
ENTERA = RunConfig(tracing_disabled=True)
CORTA = RunConfig(tracing_disabled=True, session_settings=SessionSettings(limit=8))
CASOS = [  # nombre, agente, con historial, configuración
    ("pregunta suelta", agente(pedidos_de), False, ENTERA),
    ("conversación cara", agente(buscar_pedidos), True, ENTERA),
    ("1. herramienta justa", agente(pedidos_de), True, ENTERA),
    ("2. y 8 mensajes", agente(pedidos_de), True, CORTA),
    ("3. y razonar poco", agente(pedidos_de, "low"), True, CORTA),
]


def por_dentro(resultado):
    for item in resultado.new_items:
        if item.type == "tool_call_output_item":
            print(f"    la herramienta devolvió {len(item.output.splitlines())} líneas")
    peticiones = resultado.context_wrapper.usage.request_usage_entries
    for numero, peticion in enumerate(peticiones, 1):
        print(f"    petición {numero}: {peticion.input_tokens} tokens de entrada")


async def main():
    muestras = []
    for caso, quien, con_historial, config in CASOS:
        filas, resultados = [], []
        for _ in range(3):
            sesion = await conversacion_larga() if con_historial else None
            resultado, ficha = await ejecutar(
                caso, quien, PREGUNTA, session=sesion, run_config=config
            )
            filas.append(ficha)
            resultados.append(resultado)
        muestras.append((caso, filas, resultados))

    base = statistics.median(f["dolares"] for f in muestras[0][1])
    print("caso                  llamadas entrada caché salida mediana mín.   $ veces pedido")
    for caso, filas, resultados in muestras:
        f = filas[-1]
        mediana = statistics.median(fila["segundos"] for fila in filas)
        minimo = min(fila["segundos"] for fila in filas)
        coste = statistics.median(fila["dolares"] for fila in filas)
        correctas = sum("56231" in r.final_output for r in resultados)
        print(
            f"{caso:21}{f['turnos']:>8}{f['entrada']:>8}{f['cache']:>6}{f['salida']:>7}"
            f"{round(mediana):>8}{round(minimo):>5}{coste:>8.5f}{coste / base:>5.0f}x"
            f"  {correctas}/3"
        )
        if caso == "conversación cara":
            por_dentro(resultados[-1])


if __name__ == "__main__":
    asyncio.run(main())
