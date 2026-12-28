from agents import Agent, CodeInterpreterTool, FileSearchTool, Runner
from agents import WebSearchTool
from agents.testing import ScriptedModel, assistant_message

modelo = ScriptedModel([[assistant_message("Listo.")]])
agente = Agent(
    name="Devoluciones",
    model=modelo,
    tools=[
        WebSearchTool(filters={"allowed_domains": ["boe.es"]}),
        FileSearchTool(vector_store_ids=["vs_prueba"], max_num_results=3),
        CodeInterpreterTool(tool_config={
            "type": "code_interpreter",
            "container": {"type": "auto", "file_ids": ["file_prueba"]},
        }),
    ],
)
resultado = Runner.run_sync(agente, "Hola")
assert agente.tools[0].filters.allowed_domains == ["boe.es"]
assert agente.tools[1].max_num_results == 3
assert resultado.final_output == "Listo."
modelo.assert_complete()
print("Herramientas:", [type(h).__name__ for h in agente.tools])
print("Dominios:", agente.tools[0].filters.allowed_domains)
print("Respuesta:", resultado.final_output)
