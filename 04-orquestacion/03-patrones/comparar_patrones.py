import asyncio
import statistics
import time
from typing import Literal

from agents import Agent, ModelSettings, RunConfig, Runner, handoff
from dotenv import load_dotenv
from pydantic import BaseModel

from ajustes import elegir_modelo

load_dotenv()
MODELO_LOCAL = elegir_modelo()
MODELO = MODELO_LOCAL or "gpt-6-luna"
ES_LOCAL = MODELO_LOCAL is not None
CONFIG = RunConfig(tracing_disabled=True)
PRECIO_ENTRADA = 0.10 if not ES_LOCAL else 0.0
PRECIO_SALIDA = 0.50 if not ES_LOCAL else 0.0
REPETICIONES = 3

CASOS: list[tuple[str, str]] = [
    ("Pedidos", "¿En qué estado está el pedido 56128?"),
    ("Pedidos", "¿Se ha enviado el pedido 56145?"),
    ("Pedidos", "Necesito el seguimiento del pedido 56135."),
    ("Pedidos", "Confirma si se entregó el pedido 56266."),
    ("Pedidos", "¿Dónde está ahora el pedido 56271?"),
    ("Pedidos", "¿Qué día sale el pedido 56189?"),
    ("Pedidos", "¿Sigue pendiente el pedido 56122?"),
    ("Devoluciones", "Quiero devolver el pedido 56128."),
    ("Devoluciones", "¿Cómo pido un reembolso del pedido 56145?"),
    ("Devoluciones", "Necesito cambiar la talla de mi pedido 56135."),
    ("Devoluciones", "¿Qué plazo hay para devolver unas botas?"),
    ("Devoluciones", "Las botas me quedan grandes. Quiero un cambio."),
    ("Devoluciones", "¿Se puede devolver un producto abierto?"),
    ("Devoluciones", "Quiero iniciar una devolución."),
    ("Tienda", "¿Hay Botas Aneto en talla 42?"),
    ("Tienda", "¿Cuánto cuestan las Zapatillas Ordesa?"),
    ("Tienda", "Busco botas impermeables para una ruta de un día."),
    ("Tienda", "¿Qué talla me recomiendas para Botas Aneto?"),
    ("Tienda", "¿Hay disponibilidad de Botas Teide talla 40?"),
    ("Tienda", "¿Cómo se cuidan las botas de montaña?"),
]
Categoria = Literal["Pedidos", "Devoluciones", "Tienda"]


def especialista(nombre: Categoria) -> Agent:
    return Agent(
        name=nombre,
        instructions=(
            f"Eres el especialista {nombre}. Para esta prueba de enrutamiento, "
            f"contesta solo con la palabra {nombre}."
        ),
        model=MODELO,
    )


RUTAS: tuple[Categoria, ...] = ("Pedidos", "Devoluciones", "Tienda")
AGENTES = {nombre: especialista(nombre) for nombre in RUTAS}
INSTRUCCIONES = (
    "Eres Recepcion de Brújula. Deriva cada consulta una sola vez. "
    "Pedidos atiende estado y seguimiento. Devoluciones atiende cambios, "
    "reembolsos y devoluciones. Tienda atiende catálogo, existencias, talla y cuidado. "
    "No respondas por tu cuenta."
)

RECEPCION_TRASPASO = Agent(
    name="Recepcion",
    instructions=INSTRUCCIONES,
    model=MODELO,
    handoffs=[handoff(AGENTES[nombre]) for nombre in RUTAS],
)


class Consulta(BaseModel):
    mensaje: str


NOMBRE_HERRAMIENTA: dict[str, Categoria] = {
    "consultar_pedidos": "Pedidos",
    "consultar_devoluciones": "Devoluciones",
    "consultar_tienda": "Tienda",
}


async def medir_traspaso(mensaje: str) -> tuple[str, list]:
    resultado = await Runner.run(
        RECEPCION_TRASPASO, mensaje, max_turns=3, run_config=CONFIG
    )
    return resultado.last_agent.name, [resultado]


async def medir_herramienta(mensaje: str) -> tuple[str, list]:
    anidados = []

    async def guardar(resultado) -> str:
        anidados.append(resultado)
        return str(resultado.final_output)

    herramientas = [
        AGENTES["Pedidos"].as_tool(
            tool_name="consultar_pedidos",
            tool_description="Delega una consulta sobre estado o seguimiento de pedidos.",
            parameters=Consulta,
            include_input_schema=True,
            custom_output_extractor=guardar,
        ),
        AGENTES["Devoluciones"].as_tool(
            tool_name="consultar_devoluciones",
            tool_description=(
                "Delega una consulta sobre cambios, reembolsos o devoluciones."
            ),
            parameters=Consulta,
            include_input_schema=True,
            custom_output_extractor=guardar,
        ),
        AGENTES["Tienda"].as_tool(
            tool_name="consultar_tienda",
            tool_description="Delega una consulta de catálogo, existencias o cuidado.",
            parameters=Consulta,
            include_input_schema=True,
            custom_output_extractor=guardar,
        ),
    ]
    recepcion = Agent(
        name="Recepcion",
        instructions=(
            INSTRUCCIONES
            + " Llama a exactamente una herramienta especialista y firma tú la respuesta."
        ),
        model=MODELO,
        model_settings=ModelSettings(parallel_tool_calls=True),
        tools=herramientas,
    )
    resultado = await Runner.run(recepcion, mensaje, max_turns=5, run_config=CONFIG)
    llamadas = [
        elemento.tool_name
        for elemento in resultado.new_items
        if type(elemento).__name__ == "ToolCallItem"
    ]
    ruta = NOMBRE_HERRAMIENTA[llamadas[0]] if len(llamadas) == 1 else ""
    return ruta, [resultado, *anidados]


def clasificar(mensaje: str) -> Categoria:
    texto = mensaje.casefold()
    if any(
        palabra in texto
        for palabra in (
            "devolución",
            "devolucion",
            "devolv",
            "reembols",
            "cambio",
            "cambiar",
        )
    ):
        return "Devoluciones"
    if any(
        palabra in texto
        for palabra in ("pedido", "seguimiento", "entrega", "envío", "envio")
    ):
        return "Pedidos"
    return "Tienda"


async def medir_codigo(mensaje: str) -> tuple[str, list]:
    ruta = clasificar(mensaje)
    if ruta == "Devoluciones":
        elegido = AGENTES["Devoluciones"]
    elif ruta == "Pedidos":
        elegido = AGENTES["Pedidos"]
    else:
        elegido = AGENTES["Tienda"]
    resultado = await Runner.run(elegido, mensaje, run_config=CONFIG)
    return ruta, [resultado]


def recuento_tokens(resultados: list[tuple[str, list]]) -> tuple[int, int]:
    respuestas = [
        respuesta
        for _, ejecuciones in resultados
        for ejecucion in ejecuciones
        for respuesta in ejecucion.raw_responses
    ]
    entrada = sum(respuesta.usage.input_tokens for respuesta in respuestas)
    salida = sum(respuesta.usage.output_tokens for respuesta in respuestas)
    return entrada, salida


async def ejecutar_con_limite(semaforo, operacion, mensaje):
    async with semaforo:
        return await operacion(mensaje)


async def medir(nombre: str, operacion) -> None:
    muestras = []
    for _ in range(REPETICIONES):
        semaforo = asyncio.Semaphore(2)
        inicio = time.perf_counter()
        resultados = await asyncio.gather(
            *(
                ejecutar_con_limite(semaforo, operacion, mensaje)
                for _, mensaje in CASOS
            )
        )
        segundos = time.perf_counter() - inicio
        aciertos = sum(
            ruta == esperado
            for (esperado, _), (ruta, _) in zip(CASOS, resultados)
        )
        entrada, salida = recuento_tokens(resultados)
        coste = (entrada * PRECIO_ENTRADA + salida * PRECIO_SALIDA) / 1_000_000
        muestras.append((aciertos, segundos, coste, entrada, salida))

    medianas = [
        statistics.median(muestra[indice] for muestra in muestras)
        for indice in range(5)
    ]
    print(
        f"{nombre}: mediana {REPETICIONES} tandas | {medianas[0]:g}/20 rutas | "
        f"{medianas[3]:.0f} in, {medianas[4]:.0f} out | "
        f"{medianas[1]:.1f} s | ${medianas[2]:.4f}"
    )
    print()


async def principal() -> None:
    await medir("Traspasos", medir_traspaso)
    await medir("Agentes como herramientas", medir_herramienta)
    await medir("Código e if", medir_codigo)


asyncio.run(principal())
