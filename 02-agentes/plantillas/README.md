# Plantillas del módulo 2

[`evaluador.py`](evaluador.py): un evaluador de clasificaciones con su informe.
Recibe una lista de casos con la etiqueta que puso una persona y una función
que ejecuta tu agente, y devuelve un `Informe` con la exactitud de categoría y
de urgencia, los casos sin respuesta, las categorías que no estaban previstas y
el detalle de los que fallaron. `informar()` lo escribe en texto y
`guardar()` lo deja en JSON.

```bash
uv run python 02-agentes/plantillas/evaluador.py
```

No llama a la API: `evaluar` recibe la función que ejecuta el agente, así que
puedes pasarle una de mentira en las pruebas y la de verdad al vuelo. Copia el
fichero a tu proyecto y escribe esa función:

```python
from evaluador import Caso, Prediccion, evaluar, informar


def ejecutar_agente(caso: Caso) -> Prediccion:
    resultado = Runner.run_sync(agente, caso.texto)
    return Prediccion(categoria=resultado.final_output.categoria,
                      urgencia=resultado.final_output.urgencia)


informe = evaluar(leer_casos(ruta), ejecutar_agente)
print(informar(informe))
```

Escribe el informe a un fichero con fecha y compáralo con el de la ejecución
anterior: un agente que empeora no se ve en una respuesta suelta, se ve en la
serie.