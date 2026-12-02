from contextlib import asynccontextmanager
from mcp.server.mcpserver import MCPServer
from fastapi import FastAPI, UploadFile
from fastapi.responses import FileResponse
from embedder import Embedder

embedder = Embedder()

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield

app = FastAPI(lifespan = lifespan)
@app.get("/")
def index():
    return FileResponse("test.html")

@app.post("/upload")
def upload(file: UploadFile):
    return embedder.add(file.filename, file.file)

@app.get("/search")
def search(query: str, limit:int):
    output = []
    res = embedder.search(query, limit)
    print(res)
    for item in res:
        content = embedder.get_chunk_content(item['embedding_id'])
        metadata = embedder.get_chunk_metadata(item['embedding_id'])
        output.append({
            "text":content,
            "score":item['score'],
            "filename":metadata['filename']
        })
    return output

mcp = MCPServer("File Store")

@mcp.tool()
async def search(query: str, limit: int = 5) -> list:
    return embedder.search(query, limit)

@mcp.tool()
async def delete(file_id: str):
    pass

@mcp.tool()
async def get_file_info(embedding_id: int):
    return

app.mount("/", mcp.streamable_http_app())
