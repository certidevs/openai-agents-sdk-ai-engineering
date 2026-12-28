from agents import Runner
from fastapi import FastAPI

from tienda import CUENTAS, agente

app = FastAPI()


@app.get("/pregunta")
async def pregunta():
    ana = CUENTAS["token-de-ana"]
    resultado = Runner.run_sync(agente, "¿Puedo anular mi pedido?", context=ana)
    return {"respuesta": resultado.final_output}
