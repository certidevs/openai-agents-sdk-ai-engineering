import csv
import json
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Literal

from agents import (
    Agent,
    ModelRetrySettings,
    ModelSettings,
    RunConfig,
    Runner,
    retry_policies,
)
from agents.testing import ScriptedModel, assistant_message
from dotenv import load_dotenv
from openai.types.shared import Reasoning
from pydantic import BaseModel, Field

load_dotenv()


class Etiqueta(BaseModel):
    mensaje_id: int = Field(description="Id del mensaje de entrada.")
    categoria: Literal["envio", "devolucion", "garantia", "producto", "cobro"]
    urgencia: Literal["alta", "normal"]


class Lote(BaseModel):
    resultados: list[Etiqueta]


with Path("datos/mensajes.csv").open(encoding="utf-8", newline="") as fichero:
    mensajes = list(csv.DictReader(fichero))

entrada = [
    {"mensaje_id": int(fila["mensaje_id"]), "texto": fila["texto"]}
    for fila in mensajes
]
verdad = {
    int(fila["mensaje_id"]): (fila["categoria"], fila["urgencia"])
    for fila in mensajes
}
instrucciones = """Clasifica los cuarenta mensajes de atención de Brújula, tienda de
material de montaña. Hoy es viernes 2 de enero de 2026. Devuelve cada id exactamente
una vez y en el mismo orden. Usa estas categorías: envio para entrega, seguimiento,
cambio de dirección, cancelación de un pedido antes del envío o artículo que falta en
el paquete. Devolucion es para cambio o devolución, artículo o talla equivocados recibidos.
Garantia es para defecto o reparación. Producto es para dudas de uso, talla o catálogo.
Cobro es para pago, factura, importe incorrecto o fraude. Urgencia alta si hay peligro,
fraude o perjuicio económico serio, o una fecha límite concreta dentro de los próximos
cuatro días. En los demás casos, normal. Un deseo de recibir algo pronto sin fecha límite
concreta no es urgente. No añadas explicaciones."""

modelos = [
    ("Luna", "gpt-6-luna", "none", 0.10, 0.50),
    ("Terra", "gpt-6.1-terra", "none", 1.00, 5.00),
    ("Sol", "gpt-6.2-sol", "low", 2.00, 10.00),
]
config = RunConfig(tracing_disabled=True)

for nombre, identificador, esfuerzo, precio_entrada, precio_salida in modelos:
    medidas = []
    for _ in range(3):
        agente = Agent(
            name="Clasificador",
            instructions=instrucciones,
            model=identificador,
            output_type=Lote,
            model_settings=ModelSettings(
                reasoning=Reasoning(effort=esfuerzo),
                max_tokens=2600,
                timeout=60,
                retry=ModelRetrySettings(
                    max_retries=1,
                    policy=retry_policies.network_error(),
                ),
            ),
        )
        inicio = perf_counter()
        resultado = Runner.run_sync(
            agente,
            json.dumps(entrada, ensure_ascii=False),
            run_config=config,
        )
        segundos = perf_counter() - inicio
        predichas = {
            fila.mensaje_id: (fila.categoria, fila.urgencia)
            for fila in resultado.final_output.resultados
        }
        aciertos = sum(
            predichas.get(mensaje_id) == etiqueta
            for mensaje_id, etiqueta in verdad.items()
        )
        uso = resultado.raw_responses[0].usage
        coste = (
            uso.input_tokens * precio_entrada + uso.output_tokens * precio_salida
        ) / 1_000_000
        medidas.append((aciertos, coste, segundos))

    print(
        f"{nombre}: primera {medidas[0][0]}/40, "
        f"mediana {median(x[0] for x in medidas):.0f}/40, "
        f"{median(x[1] for x in medidas) * 100:.3f} céntimos, "
        f"{median(x[2] for x in medidas):.2f} s"
    )
    print(
        f"  {identificador}, esfuerzo {esfuerzo}, "
        f"aciertos en tres pasadas: {[x[0] for x in medidas]}"
    )

# Después de la prueba real, verifica el tipo sin gastar otra llamada.
modelo_simulado = ScriptedModel(
    [[assistant_message(
        '{"resultados":[{"mensaje_id":1,"categoria":"devolucion","urgencia":"normal"}]}'
    )]]
)
prueba = Agent(
    name="Clasificador",
    instructions=instrucciones,
    model=modelo_simulado,
    output_type=Lote,
)
resultado_prueba = Runner.run_sync(
    prueba,
    "mensaje sintético",
    run_config=RunConfig(tracing_disabled=True),
)
assert isinstance(resultado_prueba.final_output, Lote)
assert resultado_prueba.final_output.resultados[0].mensaje_id == 1
assert modelo_simulado.last_call is not None
print("ScriptedModel: salida validada sin una llamada a la API")
