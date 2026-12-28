import csv
import json
import re
from pathlib import Path

from agents import Agent, RunConfig, Runner, ToolGuardrailFunctionOutput
from agents.decorators import tool, tool_input_guardrail, tool_output_guardrail
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
RE_TELEFONO = re.compile(r"\b[6789]\d{2}[\s-]?\d{3}[\s-]?\d{3}\b")
TELEFONOS_DEMO = {"56128": "600 123 456"}
EJECUCIONES: list[tuple[str, float]] = []


@tool_output_guardrail
def tapar_telefono(datos) -> ToolGuardrailFunctionOutput:
    texto = str(datos.output or "")
    if RE_TELEFONO.search(texto):
        limpio = RE_TELEFONO.sub("[teléfono oculto]", texto)
        return ToolGuardrailFunctionOutput.reject_content(limpio)
    return ToolGuardrailFunctionOutput.allow()


@tool_input_guardrail
def limite_100(datos) -> ToolGuardrailFunctionOutput:
    args = json.loads(datos.context.tool_arguments or "{}")
    importe = float(args.get("importe", 0))
    if importe > 100:
        importe_es = f"{importe:.2f}".replace(".", ",")
        return ToolGuardrailFunctionOutput.reject_content(
            f"Rechazado: {importe_es} € supera el límite de 100 €. Pide revisión."
        )
    return ToolGuardrailFunctionOutput.allow()


@tool(tool_output_guardrails=[tapar_telefono])
def ficha_cliente(pedido_id: str) -> str:
    """Devuelve la ficha básica de un pedido en pedidos.csv."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                tel = TELEFONOS_DEMO.get(pedido_id, "no disponible")
                total_es = f"{float(fila['total']):.2f}".replace(".", ",")
                return (
                    f"Pedido {pedido_id}: {fila['cliente']}, tel {tel}, "
                    f"estado {fila['estado']}, total {total_es} €."
                )
    return f"No existe el pedido {pedido_id}."


@tool(tool_input_guardrails=[limite_100])
def registrar_reembolso(pedido_id: str, importe: float) -> str:
    """Registra el reembolso del importe completo solicitado."""
    if importe > 100:
        raise ValueError("Límite de 100 € exigido dentro de la función.")
    importe_es = f"{importe:.2f}".replace(".", ",")
    EJECUCIONES.append((pedido_id, importe))
    return f"Reembolso de {importe_es} € registrado para {pedido_id}."


agente = Agent(
    name="Devoluciones",
    instructions=(
        "Atiende devoluciones de Brújula. Consulta la ficha si te piden datos y "
        "llama a registrar_reembolso con el importe solicitado. Si la barrera "
        "rechaza el reembolso, responde en una frase de hasta 12 palabras: di "
        "que no se ejecutó, cita el límite y pide revisión. No repitas la ficha "
        "ni uses punto y coma."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[ficha_cliente, registrar_reembolso],
)
if __name__ == "__main__":
    res = Runner.run_sync(
        agente,
        "Dame la ficha del pedido 56128 y reembolsa los 153,85 €.",
        max_turns=4,
        run_config=RunConfig(tracing_disabled=True),
    )
    for item in res.new_items:
        if type(item).__name__ == "ToolCallOutputItem":
            print("Visto por el modelo:", item.output)
            print()
    print("Respuesta final:", res.final_output)
    print("Reembolsos ejecutados:", EJECUCIONES)
