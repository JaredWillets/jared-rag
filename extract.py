from pathlib import Path
from pypdf import PdfReader
from docx import Document

def extract_text(path, file_type):
    path = Path(path)
    extension = path.suffix.lower()

    match file_type:
        case "pdf":
            print(path)
            reader = PdfReader(path)
            return "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        case "docx":
            document = Document(path)
            return "\n".join(
                p.text for p in document.paragraphs
            )

        case "txt" | "md" | "csv":
            return path.read_text(
                encoding="utf-8",
                errors="replace"
            )

        case _:
            raise ValueError("Unsupported file type")

def chunk_text(tokenizer, text, size = 128, overlap = 32):
    tokens = tokenizer.encode(text, add_special_tokens=False)

    for start in range(0, len(tokens.ids), size-overlap):
        end = min(len(tokens.ids), start + size)

        char_start = tokens.offsets[start][0]
        char_end = tokens.offsets[end-1][1]

        yield text[char_start:char_end], char_start, char_end

        if end == len(tokens.ids):
            break
