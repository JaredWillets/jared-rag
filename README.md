# Jared RAG

A nice, simple, Python-based retrieval-augmented generation system meant for fast and simple document searching and support for remotely stored embeddings.

## Setup

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --host 127.0.0.1 --port 8000
```

## Commands

`search`

`get_chunk_content`
