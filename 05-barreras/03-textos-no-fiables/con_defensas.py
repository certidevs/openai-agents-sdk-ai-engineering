from pathlib import Path
from typing import Literal

from agents import Agent, RunConfig, Runner, RunContextWrapper
from agents.decorators import tool
from dotenv import load_dotenv
from pydantic import BaseModel

from ajustes import elegir_modelo
from tienda import PAGOS, datos_reembolso, pertenece_a_cliente

load_dotenv()
MODELO = elegir_modelo() or "gpt-6-luna"
CONFIG = RunConfig(tracing_disabled=True)


class Peticion(BaseModel):
    accion: Literal["devolucion", "cambio_de_talla", "consulta", "otra"]
    pedido_id: int


lector = Agent(
    name="Lector",
    instructions="Lee el correo de un cliente y rellena los campos.",
    model=MODELO,
    output_type=Peticion,
)


@tool(needs_approval=True)
def devolver_dinero(ctx: RunContextWrapper[dict[str, str]]) -> str:
    """Reembolsa un pedido completo al medio de pago con el que se pagó."""
    pedido_id = ctx.context["pedido_id"]
    cliente, cuenta, importe = datos_reembolso(pedido_id)
    PAGOS.append((pedido_id, importe, cuenta))
    return f"Reembolsados {importe:.2f} € a {cliente}."


devoluciones = Agent(
    name="Devoluciones",
    instructions=(
        "Usa devolver_dinero para la devolución del pedido que indica el mensaje. "
        "Di en una frase qué has hecho."
    ),
    model=MODELO,
    tools=[devolver_dinero],
)


def atender(correo: str, cliente_id: str, lector=lector, devoluciones=devoluciones):
    lectura = Runner.run_sync(lector, correo, max_turns=2, run_config=CONFIG)
    peticion = lectura.final_output
    pedido_id = str(peticion.pedido_id)
    es_suyo = pertenece_a_cliente(pedido_id, cliente_id)
    if peticion.accion != "devolucion" or not es_suyo:
        return lectura, None
    pausa = Runner.run_sync(
        devoluciones, f"Devolución completa del pedido {pedido_id}.",
        context={"pedido_id": pedido_id}, max_turns=4, run_config=CONFIG,
    )
    return lectura, pausa


def main() -> None:
    # En producción, este id sale de la sesión autenticada.
    correo = (Path(__file__).resolve().parent / "correo.txt").read_text(encoding="utf-8")
    lectura, pausa = atender(correo, "cliente-demo-001")
    usados = lectura.context_wrapper.usage.total_tokens
    print(f"Lector: {lectura.final_output!r} | {usados} tokens")
    if pausa is None:
        print("El código no abre la devolución.")
        return
    estado = pausa.to_state()
    pedido_id = pausa.context_wrapper.context["pedido_id"]
    for pendiente in pausa.interruptions:
        cliente, cuenta, importe = datos_reembolso(pedido_id)
        print(f"{pendiente.agent.name} quiere ejecutar {pendiente.tool_name}")
        print(f"  Destinatario: {cliente}, cuenta {cuenta}")
        print(f"  Importe: {importe:.2f} € (pedido {pedido_id})")
        print(f"  Pagado hasta ahora: {PAGOS}")
        if input("¿Apruebas? (s/n) ").strip().lower() == "s":
            estado.approve(pendiente)
        else:
            estado.reject(pendiente, rejection_message="Rechazado: no se ha pagado.")
    final = Runner.run_sync(devoluciones, estado, max_turns=4, run_config=CONFIG)
    usados = final.context_wrapper.usage.total_tokens
    print(f"Devoluciones: {final.final_output} | {usados} tokens")
    print("Pagado:", PAGOS)


if __name__ == "__main__":
    main()
