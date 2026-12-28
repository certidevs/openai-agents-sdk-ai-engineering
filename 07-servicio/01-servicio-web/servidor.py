from typing import Annotated

from agents import RunConfig, Runner, SQLiteSession
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from openai.types.responses import ResponseTextDeltaEvent
from pydantic import BaseModel

from tienda import CUENTAS, Cliente, agente

BASE_SESIONES = "sesiones.db"
app = FastAPI()
portero = HTTPBearer()


def identificar(
    credencial: Annotated[HTTPAuthorizationCredentials, Depends(portero)],
) -> Cliente:
    cliente = CUENTAS.get(credencial.credentials)
    if cliente is None:
        raise HTTPException(
            401,
            "Credencial no válida",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return cliente


class Peticion(BaseModel):
    mensaje: str


@app.get("/")
def pagina():
    return FileResponse(Path(__file__).resolve().parent / "web" / "index.html")


def anotar(cliente, resultado):
    if resultado.final_output is None:
        print(f"{cliente.nombre} ha cortado: respuesta sin terminar", flush=True)
        return
    usadas = [i.tool_name for i in resultado.new_items if i.type == "tool_call_item"]
    print(
        f"{cliente.nombre}: {resultado.last_agent.name} usó {usadas}, "
        f"{resultado.context_wrapper.usage.total_tokens} tokens",
        flush=True,
    )


@app.post("/chat")
async def chat(peticion: Peticion, cliente: Annotated[Cliente, Depends(identificar)]):
    resultado = Runner.run_streamed(
        agente,
        peticion.mensaje,
        context=cliente,
        session=SQLiteSession(f"cliente-{cliente.id}", BASE_SESIONES),
        max_turns=4,
        run_config=RunConfig(tracing_disabled=True),
    )

    async def trozos():
        eventos = resultado.stream_events()
        agotado = False
        try:
            async for evento in eventos:
                if evento.type == "raw_response_event" and isinstance(
                    evento.data, ResponseTextDeltaEvent
                ):
                    yield evento.data.delta
            else:
                agotado = True
        finally:
            try:
                if not agotado:
                    resultado.cancel()
                    await eventos.aclose()
                    async for _ in resultado.stream_events():
                        pass
            finally:
                anotar(cliente, resultado)

    return StreamingResponse(trozos(), media_type="text/plain; charset=utf-8")
