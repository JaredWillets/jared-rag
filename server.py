from contextlib import asynccontextmanager
from mcp.server.mcpserver import MCPServer
from fastapi import FastAPI, UploadFile
from fastapi.responses import FileResponse
from embedder import Embedder
from pydantic import BaseModel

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
def search(query: str, limit:int) -> list:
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

class SearchResult(BaseModel):
    embedding_id: int
    score: float

class SearchResponse(BaseModel):
    results: list[SearchResult]


@mcp.tool()
async def search(query: str, limit: int = 5) -> SearchResponse:
    """Search stored file chunks for semantically similar chunks."""
    return SearchResponse(
        results = [
            SearchResult(**result) for result in embedder.search(query, limit)
        ]
    ) 

@mcp.tool()
async def get_chunk_content(embedding_id: int) -> str:
    return embedder.get_chunk_content(embedding_id)

@mcp.tool()
async def get_chunk_metadata(embedding_id: int) -> str:
    pass ## TODO

@mcp.tool()
async def delete(file_id: str):
    pass ## TODO

@mcp.tool()
async def get_file_info(embedding_id: int):
    return ## TODO

app.mount("/", mcp.streamable_http_app())
