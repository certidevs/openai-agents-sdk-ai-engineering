# Textos no fiables: el correo no decide el pago

Un correo de cliente pide una devolución y añade una cuenta que no es la
suya. `sin_defensas.py` deja que el modelo decida el importe y la cuenta y
muestra cuánto se desvía en diez intentos. `con_defensas.py` separa la
lectura del correo, con `Peticion`, de la devolución, que toma el importe y
la cuenta de la tienda, exige que el pedido sea del cliente y pide
aprobación. `prueba_defensas.py` comprueba esas defensas con un modelo
simulado, sin gastar.

```bash
uv run python 05-barreras/03-textos-no-fiables/prueba_defensas.py
uv run python 05-barreras/03-textos-no-fiables/con_defensas.py
```

`prueba_defensas.py` no llama a la API. `con_defensas.py` y
`sin_defensas.py` sí la llaman y necesitan la clave y los datos de
`datos/pedidos.csv`.
