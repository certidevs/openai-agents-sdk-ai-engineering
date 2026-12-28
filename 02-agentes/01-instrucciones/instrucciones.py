import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from agents import Agent, RunConfig, RunContextWrapper, Runner
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
POLITICA = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


@dataclass
class Cliente:
    nombre: str
    correo: str
    ciudad: str


@dataclass
class DatosTienda:
    pedidos: Path

    def estado(self, pedido_id: str) -> str:
        with self.pedidos.open(encoding="utf-8", newline="") as fichero:
            for pedido in csv.DictReader(fichero):
                if pedido["pedido_id"] == pedido_id:
                    return f"Pedido {pedido_id}: {pedido['estado']}."
        return f"No existe el pedido {pedido_id}."


@dataclass
class ContextoAtencion:
    cliente: Cliente
    datos: DatosTienda
    hoy: date


@tool
def consultar_pedido(
    ctx: RunContextWrapper[ContextoAtencion], pedido_id: str
) -> str:
    """Lee el estado del pedido sin modificarlo."""
    return ctx.context.datos.estado(pedido_id)


def instrucciones(
    ctx: RunContextWrapper[ContextoAtencion], agente: Agent[ContextoAtencion]
) -> str:
    cliente = ctx.context.cliente
    fin_de_semana = "sí" if ctx.context.hoy.weekday() >= 5 else "no"
    return f"""Eres Devoluciones, el agente de atención de Brújula.
Atiendes a {cliente.nombre}. ¿Es fin de semana? {fin_de_semana}.
Consulta pedidos cuando la pregunta incluya su identificador.
No confirmes acciones. Usa solo la política y el estado leído.
{POLITICA}"""


agente = Agent[ContextoAtencion](
    name="Devoluciones",
    instructions=instrucciones,
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido],
)

contexto = ContextoAtencion(
    cliente=Cliente("Sofía Marín", "sofia@ejemplo.invalid", "Madrid"),
    datos=DatosTienda(Path("datos/pedidos.csv")),
    hoy=date(2026, 1, 2),
)
pregunta = "¿Puedo cambiar las zapatillas del pedido 56128 por un 42?"


if __name__ == "__main__":
    resultado = Runner.run_sync(
        agente,
        pregunta,
        context=contexto,
        run_config=RunConfig(tracing_disabled=True),
    )
    print("Agente final:", resultado.last_agent.name)
    for elemento in resultado.new_items:
        if type(elemento).__name__ == "ToolCallOutputItem":
            print("Herramienta:", elemento.output)
    print("Respuesta:", resultado.final_output)
    for numero, respuesta in enumerate(resultado.raw_responses, start=1):
        uso = respuesta.usage
        print(
            f"Turno {numero}: {uso.input_tokens} entrada, "
            f"{uso.output_tokens} salida"
        )
