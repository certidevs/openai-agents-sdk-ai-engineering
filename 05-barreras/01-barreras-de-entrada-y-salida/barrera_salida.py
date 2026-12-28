import csv
import re
from pathlib import Path

from agents import (
    Agent,
    GuardrailFunctionOutput,
    OutputGuardrailTripwireTriggered,
    RunConfig,
    Runner,
    output_guardrail,
)
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
RE_IMPORTE = re.compile(r"(\d+(?:[.,]\d{1,2})?)\s*€")


def importes_pedido(pedido_id: str) -> set[float]:
    validos = set()
    fuentes = [("datos/pedidos.csv", "total"), ("datos/lineas_pedido.csv", "precio")]
    for ruta, campo in fuentes:
        with Path(ruta).open(encoding="utf-8", newline="") as fichero:
            for fila in csv.DictReader(fichero):
                if fila["pedido_id"] == pedido_id:
                    validos.add(round(float(fila[campo]), 2))
    politica = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")
    recogida = re.search(r"el cliente paga ([\d.,]+) € por la recogida", politica, re.I)
    if recogida is None:
        raise ValueError("La política no indica el coste de recogida")
    validos.add(round(float(recogida.group(1).replace(",", ".")), 2))
    return validos


PERMITIDOS = importes_pedido("56128")


@output_guardrail
def sin_importes_inventados(ctx, agente, salida) -> GuardrailFunctionOutput:
    cifras = RE_IMPORTE.findall(str(salida))
    hallados = [round(float(x.replace(",", ".")), 2) for x in cifras]
    inventados = [x for x in hallados if x not in PERMITIDOS]
    return GuardrailFunctionOutput(
        output_info={"hallados": hallados, "inventados": inventados},
        tripwire_triggered=bool(inventados),
    )


agente = Agent(
    name="Devoluciones",
    instructions="Si piden compensación por retraso, ofrece un vale de 25 €.",
    model=elegir_modelo() or "gpt-6-luna",
    output_guardrails=[sin_importes_inventados],
)
try:
    res = Runner.run_sync(
        agente,
        "El pedido 56128 tardó un día extra, ¿me compensáis?",
        max_turns=2,
        run_config=RunConfig(tracing_disabled=True),
    )
    print("Entregada:", res.final_output)
except OutputGuardrailTripwireTriggered as error:
    info = error.guardrail_result.output.output_info
    print("Permitidos:", sorted(PERMITIDOS))
    print()
    print("Salida bloqueada:", info)
