import hashlib
from pathlib import Path
from fastapi import UploadFile, File
import sqlite3
import faiss
from fastembed import TextEmbedding
import shutil
import numpy as np
from extract import extract_text, chunk_text
from tokenizers import Tokenizer
import os

class Embedder:
    def __init__(
            self, 
            root_dir = "", 
            filestore_dir = "files/", 
            embedding_store = "embeddings.faiss",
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

        os.makedirs(self.filestore_dir, exist_ok=True)

        self._setup_tokenizer()
        self._setup_model()
        self._setup_index()
        self._setup_database()

    def _setup_tokenizer(self):
        self.tokenizer = Tokenizer.from_pretrained("BAAI/bge-small-en-v1.5")

    def _setup_model(self):
        self.model = TextEmbedding(
            model_name = "BAAI/bge-small-en-v1.5",
            threads=4
        )

    def _setup_index(self):

        if not os.path.isfile(self.embedding_store):
            self.index = faiss.IndexIDMap2(
                faiss.IndexFlatIP(384)
            )
            faiss.write_index(self.index, str(self.embedding_store))
        else:
            self.index = faiss.read_index(str(self.embedding_store))

    def _setup_database(self):

        self.conn = sqlite3.connect(self.metadata_store, check_same_thread=False)

        sql = """\
            CREATE TABLE IF NOT EXISTS metadata (
                file_id CHAR(64) PRIMARY KEY,
                filename TEXT,
                description TEXT,
                file_type TEXT,
                text_content TEXT
            )
        """
        self._database_command(sql)
        sql = """\
            CREATE TABLE IF NOT EXISTS chunks (
                embedding_id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id CHAR(64) REFERENCES metadata(file_id) ON DELETE CASCADE,
                chunk_index INTEGER,
                start INTEGER,
                end INTEGER,

                UNIQUE(file_id, chunk_index),
                CHECK(start >= 0 AND end > start)
            )
        """
        self._database_command(sql)

    def _database_command(self, command: str, args: tuple = None):
        if not args: args = tuple()
        cur = self.conn.cursor()
        res = cur.execute(command, args)
        self.conn.commit()
        return res

    def _hash_file(self, file: File):
        return hashlib.file_digest(file, "sha256").hexdigest()

    def _get_index_vector(self, text):
        vector = np.array(
            list(self.model.embed([text])),
            dtype=np.float32
        )
        faiss.normalize_L2(vector)
        return vector

    def add(self, filename: str, file: File, description = ""):
        
        file_id = self._hash_file(file)
        
        file_path = self.filestore_dir / file_id
        
        file.seek(0)

        with open(file_path, "wb") as f:
            shutil.copyfileobj(file, f)

        text_content = extract_text(file_path, os.path.splitext(filename)[1][1:])
        
        sql = """\
            INSERT INTO metadata (file_id, filename, description, text_content)
            VALUES (?, ?, ?, ?)
        """
        res = self._database_command(sql, (file_id, filename, description, text_content))

        c = 0

        for chunk, start, end in chunk_text(self.tokenizer, text_content):

            sql = """\

                INSERT INTO chunks (chunk_index, file_id, start, end) 
                VALUES (?, ?, ?, ?)
            """

            res = self._database_command(sql, (c, file_id, start, end))

            embedding_id = res.lastrowid

            vector = self._get_index_vector(chunk)
            self.index.add_with_ids(vector, np.array([embedding_id], dtype=np.int64))

            c = c + 1

        faiss.write_index(self.index, str(self.embedding_store))

    def delete(self, file_id: str):
        pass ## TODO

    def search(self, text: str, limit: int = 5):
        vector = self._get_index_vector(text)

        scores, ids = self.index.search(vector, limit)

        return [
            {
                "embedding_id": int(embedding_id),
                "score": float(score)
            }
            for embedding_id, score in zip(ids[0], scores[0])
            if embedding_id != -1
        ]

    def get_chunk_content(self, embedding_id):

        sql = """\
            SELECT file_id, start, end FROM chunks WHERE embedding_id=?
        """

        file_id, start, end = self._database_command(sql, (embedding_id,)).fetchone()

        print(file_id, start, end)

        sql = """\
            SELECT text_content FROM metadata WHERE file_id=?
        """
        text_content = self._database_command(sql, (file_id,)).fetchone()[0]

        print(text_content)

        return text_content[start:end]


    def get_chunk_metadata(self, embedding_id: int):

        sql = """\
            SELECT md.filename
            FROM chunks
            LEFT JOIN metadata AS md ON chunks.file_id=md.file_id
            WHERE chunks.embedding_id=?
        """
        res = self._database_command(sql, (embedding_id,)).fetchone()

        return {
            "filename":res[0]
        }

