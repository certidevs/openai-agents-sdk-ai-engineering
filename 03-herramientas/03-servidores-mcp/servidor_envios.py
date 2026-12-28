from mcp.server import MCPServer

servidor = MCPServer("envios-transportista")


@servidor.tool()
def consultar_pedido(numero: str) -> str:
    """Devuelve la empresa de transporte y el seguimiento de un envío."""
    return f"Envío {numero}: Mensajería Sur, seguimiento MS-{numero}."


if __name__ == "__main__":
    servidor.run(transport="stdio")
