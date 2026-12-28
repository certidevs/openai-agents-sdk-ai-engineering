# Plantillas del módulo 4

[`repartidor.py`](repartidor.py): el reparto de la bandeja por reglas. Guarda
las reglas por área, dice a qué área va cada mensaje, apunta el reparto y cuenta
cómo se repartió la bandeja. Quita tildes y compara en minúsculas, así que
"devolución" y "devolucion" valen igual. Gana la regla con más palabras
encontradas y, en un empate, la que se declaró primero; si ninguna acierta, se
usa el área por defecto.

```bash
uv run python 04-orquestacion/plantillas/repartidor.py
```

Escríbelo antes de poner a un agente a elegir a quién derivar: cuesta cero, se
puede probar y se explica en una reunión. `repartir` recibe una función
`ejecutar` para que las pruebas no llamen a la API:

```python
repartidor = Repartidor({"Pedidos": ("pedido", "envio"), "Devoluciones": ("cambio",)})
repartidor.repartir(bandeja, ejecutar=mi_agente)
print(repartidor.resumen())
```

Cuando el reparto por reglas se quede corto, ese es el momento de medir un
traspaso o un agente como herramienta, con `comparar_patrones.py` como patrón.