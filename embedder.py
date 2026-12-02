import hashlib
from pathlib import Path
from fastapi import UploadFile, File
import sqlite3

class Embedder:
    def __init__(self, root_dir = "", filestore_dir = "files/", embedding_dir = "embeddings.faiss", metadata_store = "metadata.db", hash_function = "sha256"):
        self.root_dir = Path(root_dir)
        self.embedding_store = self.root_dir / embedding_store
        self.metadata_store = self.root_dir / metadata_store
        self.filestore_dir = self.root_dir / filestore_dir

        self.hash_function = hash_function

        self.conn = sqlite3.connect(self.metadata_store)
        # self.index = faiss.

    def add(filename: str, file: File):

