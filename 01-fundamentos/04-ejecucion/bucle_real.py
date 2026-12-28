import csv
import textwrap
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
RUTA_POLITICA = Path("datos/politicas/devoluciones.md")


def extraer_seccion(titulo: str) -> str:
    texto = RUTA_POLITICA.read_text(encoding="utf-8")
    inicio = texto.find(f"## {titulo}")
    if inicio == -1:
        return f"No hay una sección {titulo} en la política."
    fin = texto.find("\n## ", inicio + 1)
    return texto[inicio:fin if fin != -1 else None].strip()


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado registrado del pedido, sin modificarlo."""
    ruta = Path("datos/pedidos.csv")
    with ruta.open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


@tool
def consultar_politica(tema: str) -> str:
    """Lee los plazos y costes de devolución desde la política de la tienda."""
    return "\n\n".join(
        (extraer_seccion("Plazo"), extraer_seccion("Coste"))
    )


agente = Agent(
    name="Devoluciones",
    instructions=(
        "Atiende preguntas de devolución de Brújula. Si preguntan por un "
        "pedido, consulta consultar_pedido. Si preguntan por plazo o coste, "
        "consulta consultar_politica. Si hacen ambas preguntas, usa ambas "
        "herramientas antes de responder. No inventes la fecha de entrega: "
        "la fecha del CSV es la de compra. Responde en español, en texto "
        "plano y sin Markdown. No prometas acciones que las herramientas "
        "no pueden "
        "realizar."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido, consultar_politica],
)
config = RunConfig(tracing_disabled=True)


def imprimir_resultado(titulo: str, resultado) -> None:
    print(titulo)
    print("Agente final:", resultado.last_agent.name)
    print(
        textwrap.fill(
            " ".join(resultado.final_output.split()),
            width=96,
            initial_indent="Respuesta: ",
            subsequent_indent="  ",
            break_long_words=False,
        )
    )
    print("Elementos de new_items, en orden:")
    llamada_anterior = False
    for numero, elemento in enumerate(resultado.new_items, start=1):
        tipo = type(elemento).__name__
        if tipo == "ToolCallItem" and llamada_anterior:
            print()
        if tipo == "ToolCallItem":
            detalle = elemento.tool_name
        elif tipo == "ToolCallOutputItem":
            detalle = " ".join(elemento.output.split())
            limite = 96 - len(f"{numero}. {tipo}: ")
            detalle = textwrap.shorten(detalle, width=limite, placeholder="...")
        else:
            detalle = ""
        print(f"{numero}. {tipo}: {detalle}")
        llamada_anterior = tipo == "ToolCallItem"
    print("Turnos del modelo:", len(resultado.raw_responses))
    for numero, respuesta in enumerate(resultado.raw_responses, start=1):
        uso = respuesta.usage
        if uso is None:
            print(f"Turno {numero}: tokens no informados")
        else:
            print(
                f"Turno {numero}: {uso.input_tokens} entrada, "
                f"{uso.output_tokens} salida"
            )


pregunta = (
    "El pedido 56128 aparece como entregado. Quiero devolver sus zapatillas: "
    "¿cuál es el plazo y cuánto cuesta la recogida?"
)
primero = Runner.run_sync(agente, pregunta, run_config=config)
imprimir_resultado("Consulta inicial", primero)

entrada = primero.to_input_list() + [
    {"role": "user", "content": "¿Y si lo devuelvo en una tienda física?"}
]
print("Elementos reenviados:", len(entrada))
segundo = Runner.run_sync(agente, entrada, run_config=config)
imprimir_resultado("Seguimiento con historial", segundo)
