from contextlib import asynccontextmanager
from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI, UploadFile
from embedder import Embedder

embedder = Embedder()

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield
app = FastAPI(lifespan = lifespan)

@app.post("/upload")
def upload(file: UploadFile):
    return embedder.add(file.filename, file.file)


mcp = MCPServer("File Store")

@mcp.tool()
async def search_files(query: str, limit: int = 5) -> list:
    return 

@mcp.tool()
async delete_file(file_id: str):
    pass

app.mount("/", mcp.streamable_http_app())
