from dataclasses import asdict

from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

from instrucciones import agente, contexto, instrucciones, pregunta


def comprobar(con_ficha: bool) -> tuple[str, bool, bool]:
    def construir(ctx, agente_actual):
        texto = instrucciones(ctx, agente_actual)
        if con_ficha:
            texto += f"\nFicha completa: {asdict(ctx.context.cliente)}"
        return texto

    modelo = ScriptedModel([[assistant_message("Entendido.")]])
    prueba = agente.clone(model=modelo, instructions=construir)
    Runner.run_sync(
        prueba,
        pregunta,
        context=contexto,
        run_config=RunConfig(tracing_disabled=True),
    )
    llamada = modelo.last_call
    peticion = f"{llamada.system_instructions} {llamada.input}"
    nombre = "Sofía Marín" in peticion
    correo = contexto.cliente.correo in peticion
    return llamada.system_instructions, nombre, correo


normal, nombre, correo_normal = comprobar(False)
ficha, nombre_ficha, correo_ficha = comprobar(True)
assert nombre and not correo_normal and nombre_ficha and correo_ficha
print("Nombre escrito en instrucciones:", "Sofía Marín" in normal)
print("Correo con contexto normal:", correo_normal)
print("Correo con ficha completa:", correo_ficha)
print("Comprobación con ScriptedModel: correcta")
