import csv
from pathlib import Path

import duckdb
from dotenv import load_dotenv

from clasificador import ejecutar

load_dotenv()
with Path("datos/mensajes.csv").open(encoding="utf-8", newline="") as fichero:
    mensajes = list(csv.DictReader(fichero))[:10]

con = duckdb.connect("clasificaciones.duckdb")
con.execute("""
    CREATE OR REPLACE TABLE pedidos AS
    SELECT CAST(pedido_id AS VARCHAR) AS pedido_id, estado
    FROM read_csv_auto('datos/pedidos.csv', header=True)
""")
con.execute("""
    CREATE OR REPLACE TABLE clasificaciones (
        mensaje_id INTEGER, categoria VARCHAR, urgencia VARCHAR,
        pedido_id VARCHAR, pedido_verificado BOOLEAN, resumen VARCHAR
    )
""")
con.execute("""
    CREATE OR REPLACE TABLE avisos_revision (
        mensaje_id INTEGER, pedido_id VARCHAR, resumen VARCHAR
    )
""")

resultados = []
tokens_entrada = 0
tokens_salida = 0
for fila in mensajes:
    mensaje_id = int(fila["mensaje_id"])
    ejecucion = ejecutar(fila["texto"])
    incidencia = ejecucion.final_output
    uso = ejecucion.raw_responses[0].usage
    tokens_entrada += uso.input_tokens
    tokens_salida += uso.output_tokens

    existe = None
    if incidencia.pedido_id is not None:
        existe = con.execute(
            "SELECT EXISTS(SELECT 1 FROM pedidos WHERE pedido_id = ?)",
            [str(incidencia.pedido_id)],
        ).fetchone()[0]

    pedido = str(incidencia.pedido_id) if incidencia.pedido_id is not None else None
    con.execute(
        "INSERT INTO clasificaciones VALUES (?, ?, ?, ?, ?, ?)",
        [mensaje_id, incidencia.categoria, incidencia.urgencia,
         pedido, existe, incidencia.resumen],
    )
    if incidencia.urgencia == "alta":
        con.execute(
            "INSERT INTO avisos_revision VALUES (?, ?, ?)",
            [mensaje_id, pedido, incidencia.resumen],
        )
    resultados.append((fila, incidencia, existe))

print("ID  categoria   urgencia pedido  en_tienda")
for fila, incidencia, existe in resultados:
    pedido = str(incidencia.pedido_id) if incidencia.pedido_id is not None else "-"
    verificado = "-" if existe is None else ("sí" if existe else "no")
    print(
        f"{int(fila['mensaje_id']):>2}  {incidencia.categoria:<10} "
        f"{incidencia.urgencia:<8} {pedido:<7} {verificado}"
    )

aciertos = sum(
    incidencia.categoria == fila["categoria"]
    and incidencia.urgencia == fila["urgencia"]
    for fila, incidencia, _ in resultados
)
alertas = con.execute(
    "SELECT mensaje_id FROM avisos_revision ORDER BY mensaje_id"
).fetchall()
print(f"Aciertos de categoría y urgencia: {aciertos}/10")
print("Avisos para revisión humana:", [fila[0] for fila in alertas])
print(f"Tokens: {tokens_entrada} entrada + {tokens_salida} salida")
con.close()
