from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI, UploadFile
from embedding import Embedder

embedder = Embedder()

mcp = MCPServer("File Store")

@mcp.tool()
async def search_files(query: str, limit: int = 5) -> list:
    return 
