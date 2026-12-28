import duckdb

from clasificador import ejecutar

con = duckdb.connect()
con.execute("""
    CREATE TABLE pedidos AS
    SELECT CAST(pedido_id AS VARCHAR) AS pedido_id
    FROM read_csv_auto('datos/pedidos.csv', header=True)
""")

casos = [
    (
        "Dos números",
        "No sé si mi pedido era el 56128 o el 56271. Quiero cambiar las zapatillas.",
    ),
    (
        "Sin número",
        "¿Las botas Teide valen para crampones semiautomáticos?",
    ),
    (
        "Número no registrado",
        "No llega el pedido 99999. ¿Dónde está?",
    ),
]
for nombre, mensaje in casos:
    resultado = ejecutar(mensaje)
    incidencia = resultado.final_output
    if incidencia.pedido_id is None:
        if nombre == "Dos números":
            estado = "dos candidatos, no se elige uno"
        else:
            estado = "el mensaje no indica pedido"
    else:
        existe = con.execute(
            "SELECT EXISTS(SELECT 1 FROM pedidos WHERE pedido_id = ?)",
            [str(incidencia.pedido_id)],
        ).fetchone()[0]
        estado = "en pedidos.csv" if existe else "NO está en pedidos.csv"
    print(f"{nombre}: pedido_id={incidencia.pedido_id}, {estado}")
con.close()
