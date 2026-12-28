from agents import RunConfig, Runner
from agents.exceptions import ModelBehaviorError
from agents.testing import ScriptedModel, assistant_message

from clasificador import Incidencia, agente

configuracion_local = RunConfig(tracing_disabled=True)
modelo_correcto = ScriptedModel([[
    assistant_message(
        '{"categoria":"envio","urgencia":"alta","pedido_id":99999,'
        '"resumen":"El seguimiento no avanza."}'
    )
]])
prueba = agente.clone(model=modelo_correcto)
resultado = Runner.run_sync(
    prueba,
    "El pedido 99999 no llega.",
    run_config=configuracion_local,
)
assert isinstance(resultado.final_output, Incidencia)
assert resultado.final_output.pedido_id == 99999
assert modelo_correcto.last_call is not None
print("ScriptedModel: objeto Incidencia validado, sin llamada a la API")

modelo_incompleto = ScriptedModel([[
    assistant_message('{"categoria":"envio","urgencia":"normal"}')
]])
prueba_incompleta = agente.clone(model=modelo_incompleto)
try:
    Runner.run_sync(
        prueba_incompleta,
        "El pedido está en camino.",
        run_config=configuracion_local,
    )
except ModelBehaviorError:
    print("Salida incompleta: ModelBehaviorError, falta el esquema requerido")
else:
    raise AssertionError("Se aceptó una salida que no contiene pedido_id ni resumen")
