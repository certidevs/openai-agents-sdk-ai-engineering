import asyncio
import csv
import statistics
import time
from pathlib import Path

from agents import Runner

from sistema import CONFIG, MODELO, atencion, recepcion

PRECIO_ENTRADA = 0.10 if isinstance(MODELO, str) else 0.0
PRECIO_SALIDA = 0.50 if isinstance(MODELO, str) else 0.0
REPETICIONES = 3
RUTA_FINAL = {
    "Pedidos": "Pedidos",
    "Devoluciones": "Devoluciones",
    "Recepcion": "Tienda",
}


def area_esperada(categoria: str) -> str:
    if categoria in ("envio", "cobro"):
        return "Pedidos"
    if categoria in ("devolucion", "garantia"):
        return "Devoluciones"
    return "Tienda"


def nombres_herramientas(resultado) -> list[str]:
    nombres = []
    for elemento in resultado.new_items:
        tipo = type(elemento).__name__
        if tipo == "ToolCallItem":
            nombres.append(elemento.tool_name)
        elif tipo == "HandoffCallItem":
            nombres.append(elemento.raw_item.name)
    return nombres


def contar_tokens(resultados) -> tuple[int, int]:
    respuestas = [r for resultado in resultados for r in resultado.raw_responses]
    entrada = sum(r.usage.input_tokens for r in respuestas)
    salida = sum(r.usage.output_tokens for r in respuestas)
    return entrada, salida


async def medir_con_tres(mensaje: str):
    resultado = await Runner.run(recepcion, mensaje, max_turns=6, run_config=CONFIG)
    ruta = RUTA_FINAL.get(resultado.last_agent.name, "")
    return ruta, resultado, nombres_herramientas(resultado)


def area_declarada(respuesta: str) -> str:
    primera_linea = respuesta.splitlines()[0].casefold()
    if "area:" not in primera_linea:
        return ""
    etiqueta = primera_linea.split("area:", maxsplit=1)[1]
    for palabra, area in (("pedid", "Pedidos"), ("devoluc", "Devoluciones"),
                          ("tienda", "Tienda")):
        if palabra in etiqueta:
            return area
    return ""


async def medir_con_uno(mensaje: str):
    resultado = await Runner.run(atencion, mensaje, max_turns=6, run_config=CONFIG)
    ruta = area_declarada(resultado.final_output)
    return ruta, resultado, nombres_herramientas(resultado)


async def limitar(semaforo, operacion, mensaje):
    async with semaforo:
        return await operacion(mensaje)


async def medir(filas, operacion):
    semaforo = asyncio.Semaphore(2)
    inicio = time.perf_counter()
    resultados = await asyncio.gather(
        *(limitar(semaforo, operacion, fila["texto"]) for fila in filas)
    )
    segundos = time.perf_counter() - inicio
    aciertos = sum(
        ruta == area_esperada(fila["categoria"])
        for fila, (ruta, _, _) in zip(filas, resultados)
    )
    entrada, salida = contar_tokens([resultado for _, resultado, _ in resultados])
    coste = (entrada * PRECIO_ENTRADA + salida * PRECIO_SALIDA) / 1_000_000
    return resultados, aciertos, segundos, coste


async def principal() -> None:
    with Path("datos/mensajes.csv").open(encoding="utf-8", newline="") as fichero:
        filas = list(csv.DictReader(fichero))
    if len(filas) != 40:
        raise ValueError(f"Se esperaban 40 mensajes y hay {len(filas)}")

    rondas = []
    ventajas_tres = {}
    ventajas_uno = {}
    for repeticion in range(1, REPETICIONES + 1):
        tres, aciertos_tres, segundos_tres, coste_tres = await medir(
            filas, medir_con_tres
        )
        uno, aciertos_uno, segundos_uno, coste_uno = await medir(filas, medir_con_uno)
        rondas.append(
            (
                tres,
                uno,
                aciertos_tres,
                aciertos_uno,
                segundos_tres,
                segundos_uno,
                coste_tres,
                coste_uno,
            )
        )
        print(
            f"Vuelta {repeticion} | tres: {aciertos_tres}/40, {segundos_tres:.1f} s, "
            f"${coste_tres:.4f} | uno: {aciertos_uno}/40, {segundos_uno:.1f} s, "
            f"${coste_uno:.4f}"
        )
        for fila, resultado_tres, resultado_uno in zip(filas, tres, uno):
            esperado = area_esperada(fila["categoria"])
            gana_tres = resultado_tres[0] == esperado and resultado_uno[0] != esperado
            gana_uno = resultado_uno[0] == esperado and resultado_tres[0] != esperado
            if gana_tres:
                ventajas_tres[fila["mensaje_id"]] = (
                    ventajas_tres.get(fila["mensaje_id"], 0) + 1
                )
            if gana_uno:
                id_mensaje = fila["mensaje_id"]
                ventajas_uno[id_mensaje] = ventajas_uno.get(id_mensaje, 0) + 1

    def mediana(posicion: int) -> float:
        return statistics.median(ronda[posicion] for ronda in rondas)

    print(
        f"Mediana tres: {mediana(2):.0f}/40 rutas | {mediana(4):.1f} s | "
        f"${mediana(6):.4f}"
    )
    print()
    print(
        f"Mediana uno: {mediana(3):.0f}/40 rutas | {mediana(5):.1f} s | "
        f"${mediana(7):.4f}"
    )
    print()
    gana_tres_estable = [id_ for id_, veces in ventajas_tres.items() if veces >= 2]
    gana_uno_estable = [id_ for id_, veces in ventajas_uno.items() if veces >= 2]
    print(
        "Mejora repetida de tres agentes (>=2/3):",
        ", ".join(gana_tres_estable) or "ninguna",
    )
    print(
        "Mejora repetida del agente único (>=2/3):",
        ", ".join(gana_uno_estable) or "ninguna",
    )
    indice_37 = next(i for i, fila in enumerate(filas) if fila["mensaje_id"] == "37")
    esperado_37 = area_esperada(filas[indice_37]["categoria"])
    rutas_tres_37 = [ronda[0][indice_37][0] for ronda in rondas]
    rutas_uno_37 = [ronda[1][indice_37][0] for ronda in rondas]
    print(
        f"Mensaje 37: esperado {esperado_37} | tres {rutas_tres_37} | "
        f"uno {rutas_uno_37}"
    )

    tres, uno = rondas[-1][0], rondas[-1][1]
    indice = next(i for i, fila in enumerate(filas) if fila["mensaje_id"] == "1")
    fila = filas[indice]
    ruta, resultado, herramientas = tres[indice]
    entrada, salida = contar_tokens([resultado])
    print(
        f"Tres #{fila['mensaje_id']}: {ruta} | "
        f"{', '.join(herramientas)} | {entrada}/{salida} tokens"
    )
    print()
    ruta, resultado, herramientas = uno[indice]
    entrada, salida = contar_tokens([resultado])
    print(
        f"Uno #{fila['mensaje_id']}: {ruta} | "
        f"{', '.join(herramientas)} | {entrada}/{salida} tokens"
    )


asyncio.run(principal())
