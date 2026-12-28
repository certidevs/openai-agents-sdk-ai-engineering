import json
import time
from pathlib import Path

from agents import Runner

# dólares por millón de tokens: entrada, leídos de la caché, escritos en ella y salida
PRECIOS = {
    "gpt-6-luna": (0.10, 0.01, 0.125, 0.50),
    "gpt-6.2-sol": (2.00, 0.10, 2.50, 10.00),
}


def coste(modelo, uso):
    entrada, leido, escrito, salida = PRECIOS[modelo]
    detalle = uso.input_tokens_details
    normales = uso.input_tokens - detalle.cached_tokens - detalle.cache_write_tokens
    total = normales * entrada + detalle.cached_tokens * leido
    total += detalle.cache_write_tokens * escrito + uso.output_tokens * salida
    return total / 1e6


async def ejecutar(caso, agente, pregunta, **opciones):
    """Ejecuta el agente y añade a uso.jsonl lo que ha gastado."""
    inicio = time.perf_counter()
    resultado = await Runner.run(agente, pregunta, **opciones)
    uso = resultado.context_wrapper.usage
    ficha = {
        "caso": caso,
        "modelo": agente.model,
        "turnos": uso.requests,
        "entrada": uso.input_tokens,
        "cache": uso.input_tokens_details.cached_tokens,
        "salida": uso.output_tokens,
        "segundos": round(time.perf_counter() - inicio, 1),
        "dolares": round(coste(agente.model, uso), 6),
    }
    with Path("uso.jsonl").open("a", encoding="utf-8") as fichero:
        fichero.write(json.dumps(ficha, ensure_ascii=False) + "\n")
    return resultado, ficha
