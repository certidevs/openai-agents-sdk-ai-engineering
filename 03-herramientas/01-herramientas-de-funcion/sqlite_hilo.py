import csv
import sqlite3
from contextlib import closing

from agents import Agent, Runner, set_tracing_disabled
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call

set_tracing_disabled(True)
conexion = sqlite3.connect("pedidos.db")
conexion.execute("DROP TABLE IF EXISTS pedidos")
conexion.execute("CREATE TABLE pedidos (pedido_id TEXT PRIMARY KEY, estado TEXT)")
with open("datos/pedidos.csv", encoding="utf-8", newline="") as fichero:
    filas = ((f["pedido_id"], f["estado"]) for f in csv.DictReader(fichero))
    conexion.executemany("INSERT INTO pedidos VALUES (?, ?)", filas)
conexion.commit()


@tool
def con_conexion_fuera(pedido_id: str) -> str:
    """Consulta un pedido reutilizando una conexión global."""
    sql = "SELECT estado FROM pedidos WHERE pedido_id = ?"
    fila = conexion.execute(sql, (pedido_id,)).fetchone()
    return fila[0] if fila else "No existe"


@tool
def con_conexion_dentro(pedido_id: str) -> str:
    """Consulta un pedido abriendo la conexión dentro de la función."""
    sql = "SELECT estado FROM pedidos WHERE pedido_id = ?"
    with closing(sqlite3.connect("pedidos.db")) as propia:
        fila = propia.execute(sql, (pedido_id,)).fetchone()
    return fila[0] if fila else "No existe"


for caso, herramienta in [
    ("fuera", con_conexion_fuera),
    ("dentro", con_conexion_dentro),
]:
    modelo = ScriptedModel([
        [function_call(herramienta.name, {"pedido_id": "56128"}, call_id="c1")],
        [assistant_message("Consulta terminada.")],
    ])
    agente = Agent(name="Devoluciones", model=modelo, tools=[herramienta])
    Runner.run_sync(agente, "Estado del pedido 56128")
    print(f"{caso}: {modelo.last_call.input[-1]['output']}")
conexion.close()
