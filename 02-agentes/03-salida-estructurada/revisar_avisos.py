import duckdb

con = duckdb.connect("clasificaciones.duckdb", read_only=True)
avisos = con.execute(
    "SELECT mensaje_id, pedido_id, resumen FROM avisos_revision "
    "ORDER BY mensaje_id"
).fetchall()
print("Avisos pendientes:", len(avisos))
for mensaje_id, pedido_id, resumen in avisos:
    pedido = pedido_id if pedido_id is not None else "sin pedido"
    print(f"Mensaje {mensaje_id} | pedido {pedido} | {resumen}")
con.close()
