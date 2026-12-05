# Jared RAG

A nice, simple, Python-based retrieval-augmented generation system meant for fast and simple document searching and support for remotely stored embeddings.

**This is still in development, do not put this into any environment yet. Improved documentation coming very soon.**

## Setup

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --host 127.0.0.1 --port 8000
```

## Commands

### `search`

Parameter | Description
--- | ---
`query` | A short description of the content being searched for
`limit` | The upper limit of the number of matches to be sent

### `get_chunk_content`

## API

### `search`

### `upload`


