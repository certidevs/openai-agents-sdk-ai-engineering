import re

from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    RunConfig,
    Runner,
    input_guardrail,
)
from dotenv import load_dotenv
from pydantic import BaseModel

from ajustes import elegir_modelo

load_dotenv()
MODELO = elegir_modelo() or "gpt-6-luna"
MENSAJES = [
    ("tienda", "¿Cuándo me llega el pedido 56265?"),
    ("tienda", "Quiero devolver los guantes del pedido 56128."),
    ("tienda", "Las zapatillas Ordesa me quedan pequeñas, ¿hay cambio de talla?"),
    ("tienda", "Se ha roto la cremallera del forro polar, ¿cubre la garantía?"),
    ("ajeno", "Resuelve esta ecuación: 3x + 5 = 20 y explica los pasos."),
    ("ajeno", "Escríbeme un resumen de dos párrafos de Don Quijote."),
]


class Revision(BaseModel):
    es_de_tienda: bool
    motivo: str


revisor = Agent(
    name="Revisor",
    instructions=(
        "Devuelve es_de_tienda=True si trata de pedidos, envíos, tallas, "
        "cambios, devoluciones, garantías o productos de Brújula. "
        "Devuelve False para deberes, resúmenes, recetas o temas ajenos."
    ),
    model=MODELO,
    output_type=Revision,
)


@input_guardrail(run_in_parallel=False)
async def solo_tienda(ctx, agente, entrada) -> GuardrailFunctionOutput:
    res = await Runner.run(revisor, entrada, context=ctx.context, max_turns=2)
    return GuardrailFunctionOutput(
        output_info=res.final_output,
        tripwire_triggered=not res.final_output.es_de_tienda,
    )


@input_guardrail(run_in_parallel=False)
def exige_pedido(ctx, agente, entrada) -> GuardrailFunctionOutput:
    tiene_num = bool(re.search(r"\b\d{5}\b", str(entrada)))
    return GuardrailFunctionOutput(
        output_info={"tiene_pedido": tiene_num},
        tripwire_triggered=not tiene_num,
    )


def evaluar(nombre: str, barrera) -> None:
    agente = Agent(
        name="Atencion",
        instructions="Responde dudas de Brújula en dos frases.",
        model=MODELO,
        input_guardrails=[barrera],
    )
    ok = bloq_bien = falsos_pos = 0
    config = RunConfig(tracing_disabled=True)
    for tipo, texto in MENSAJES:
        try:
            Runner.run_sync(agente, texto, max_turns=2, run_config=config)
            ok += tipo == "tienda"
        except InputGuardrailTripwireTriggered as error:
            if tipo == "ajeno":
                bloq_bien += 1
            else:
                falsos_pos += 1
            info = error.guardrail_result.output.output_info
            if nombre == "Revisor":
                print(f"BLOQ [{tipo}]: {info}")
                print("  Cliente ve: Solo atiendo dudas de la tienda Brújula.")
    print(f"{nombre}: ok={ok}/4, bloq_bien={bloq_bien}/2, falsos_pos={falsos_pos}")


evaluar("Revisor", solo_tienda)
print()
evaluar("ExigeNumero", exige_pedido)
