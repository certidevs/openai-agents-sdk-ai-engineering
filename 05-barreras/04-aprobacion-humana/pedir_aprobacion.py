import json
import re
from datetime import date
from pathlib import Path

from agents import RunConfig, Runner

from sistema_devoluciones import DEVOLUCIONES, agente, leer_lineas, leer_pedido

resultado = Runner.run_sync(
    agente,
    "Devuelve 153.85 € del pedido 56128. Quiero devolver todos los artículos porque las zapatillas me quedan pequeñas.",
    max_turns=4,
    run_config=RunConfig(tracing_disabled=True),
)
print("Interrupciones:", len(resultado.interruptions))
for item in resultado.interruptions:
    datos = json.loads(item.arguments or "{}")
    pedido = leer_pedido(datos["pedido_id"])
    print(
        "Propuesta del agente:",
        item.tool_name,
        datos["pedido_id"],
        f"{float(datos['importe']):.2f} €",
    )
    print("Motivo:", datos["motivo"])
    print(
        "Ficha del pedido en CSV:",
        pedido["cliente"],
        "|",
        pedido["estado"],
        "|",
        pedido["fecha"][:10],
        "| total",
        f"{float(pedido['total']):.2f} €",
    )
    lineas = leer_lineas(datos["pedido_id"])
    productos = " | ".join(
        f"{fila['unidades']} x {fila['producto']}: "
        f"{int(fila['unidades']) * float(fila['precio']) * (1 - float(fila['descuento'])):.2f} €"
        for fila in lineas
    )
    print("Productos:", productos)
    politica = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")
    recogida = re.search(r"el cliente paga ([\d.,]+) € por la recogida", politica, re.I)
    if recogida is None:
        raise ValueError("La política no indica el coste de recogida")
    coste_recogida = float(recogida.group(1).replace(",", "."))
    total = float(pedido["total"])
    reembolso_maximo = round(total - coste_recogida, 2)
    print(
        f"Importe propuesto: {float(datos['importe']):.2f} € | "
        f"Total: {total:.2f} € | Recogida: {coste_recogida:.2f} € | "
        f"Reembolso máximo: {reembolso_maximo:.2f} €"
    )
    print("Almacén: revisar estado y embalaje del producto")
    fecha_compra = date.fromisoformat(pedido["fecha"][:10])
    dentro_del_plazo_especial = date(2025, 11, 15) <= fecha_compra <= date(2025, 12, 24)
    if dentro_del_plazo_especial and "31 de enero" in politica:
        plazo = "Plazo especial hasta 31 de enero"
    else:
        plazo = "Revisar el plazo en devoluciones.md"
    print(plazo)
print()
print("Devoluciones registradas:", DEVOLUCIONES)
print()
Path("pausa.txt").write_text(resultado.to_state().to_string(), encoding="utf-8")
print("Estado guardado en pausa.txt | final_output:", resultado.final_output)
