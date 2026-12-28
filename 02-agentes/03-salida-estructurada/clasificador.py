from pathlib import Path
from typing import Literal

from agents import Agent, ModelSettings, RunConfig, Runner
from dotenv import load_dotenv
from openai.types.shared import Reasoning
from pydantic import BaseModel, Field

from ajustes import elegir_modelo

load_dotenv()


class Incidencia(BaseModel):
    categoria: Literal["envio", "devolucion", "garantia", "producto", "cobro"]
    urgencia: Literal["alta", "normal"]
    pedido_id: int | None = Field(
        description="Número citado en el mensaje. Usa null si no aparece o es ambiguo."
    )
    resumen: str = Field(description="Resumen breve, sin añadir hechos.")


archivos_politica = Path("datos/politicas")
politicas = "\n\n".join(
    (archivos_politica / nombre).read_text(encoding="utf-8")
    for nombre in ("envios.md", "devoluciones.md", "garantia.md", "calzado.md")
)

INSTRUCCIONES = f"""Clasificas mensajes de atención de una tienda de material de montaña.
Hoy es viernes 2 de enero de 2026.

Categorías:
- envio: plazos, seguimiento, dirección, cancelación antes del envío o paquete perdido.
- devolucion: cambio, devolución del producto o reembolso tras devolver un producto.
- garantia: defecto de fabricación o reparación.
- producto: dudas de talla, compatibilidad, uso o catálogo.
- cobro: pago, factura, importe duplicado o reembolso pendiente de un pedido cancelado.

Marca urgencia alta solo si hay riesgo, fraude, perjuicio económico serio o una fecha
límite concreta dentro de los próximos cuatro días. En el resto, normal. No conviertas
un deseo de recibir algo pronto en una urgencia si no hay una fecha límite concreta.
Copia un número de pedido solo si aparece en el texto. Si no aparece, o hay dos números
posibles, devuelve pedido_id=null. No deduzcas un pedido de otros datos. No inventes
hechos y resume en una frase corta.

Políticas de la tienda:
{politicas}
"""

agente = Agent(
    name="Clasificador",
    instructions=INSTRUCCIONES,
    model=elegir_modelo() or "gpt-6-luna",
    output_type=Incidencia,
    model_settings=ModelSettings(
        reasoning=Reasoning(effort="low"),
        timeout=30,
    ),
)

configuracion = RunConfig(tracing_disabled=True)


def ejecutar(mensaje: str):
    return Runner.run_sync(agente, mensaje, run_config=configuracion)
