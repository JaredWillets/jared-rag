import hashlib
from pathlib import Path
from fastapi import UploadFile, File
import sqlite3
import faiss

class Embedder:
    def __init__(
            self, 
            root_dir = "", 
            filestore_dir = "files/", 
            embedding_dir = "embeddings.faiss",
            metadata_store = "metadata.db",
            hash_function = "sha256",
            file_organization = "2:"
    ):
        self.root_dir = Path(root_dir)
        self.embedding_store = self.root_dir / embedding_store
        self.metadata_store = self.root_dir / metadata_store
        self.filestore_dir = self.root_dir / filestore_dir

        self.hash_function = hash_function
        self.file_organization = file_organization


        if not os.path.isfile(embedding_store):
            self.index = faiss.IndexFlatIP(384)
            faiss.write_index(self.index, self.embedding_store)
        else:
            self.index = faiss.read_index(self.embedding_store)

        self.conn = sqlite3.connect(self.metadata_store)

    def _database_command(self, command, args):
        cur = self.conn.cursor()
        cur.execute(command, args)

    def _database_setup(self):
        sql = """\
            CREATE TABLE IF NOT EXISTS metadata (
                embedding_id CHAR(64)
        """
        self._database_command(sql, (,))

    def add(filename: str, file: File, description = ""):


        pass ## TODO

    def delete(file_id: str):
        pass ## TODO
