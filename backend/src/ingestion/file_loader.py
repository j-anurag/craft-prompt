import os
import tempfile
import uuid
from llama_index.core import Document
from llama_index.readers.file import PDFReader
from src.utils.helpers import get_file_extension
from src.utils.logger import get_logger

logger = get_logger(__name__)

class FileLoader:
    def load_file(self, file_path: str, filename: str, session_id: str) -> list[Document]:
        ext = get_file_extension(filename)
        docs = []
        
        try:
            if ext == "pdf":
                reader = PDFReader()
                docs = reader.load_data(file_path)
            elif ext in ["md", "txt"]:
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
                docs = [Document(text=text)]
            else:
                raise ValueError(f"Unsupported file type: {ext}")
            
            # Add metadata
            for doc in docs:
                if not isinstance(doc.metadata, dict):
                    doc.metadata = {}
                doc.metadata.update({
                    "filename": filename,
                    "file_type": ext,
                    "session_id": session_id,
                    "source": file_path
                })
            
            logger.info(f"Loaded {len(docs)} documents from {filename}")
            return docs
            
        except Exception as e:
            logger.error(f"Failed to load file {filename}: {str(e)}")
            raise RuntimeError(f"Failed to load file {filename}: {str(e)}")

    def load_bytes(self, file_bytes: bytes, filename: str, session_id: str) -> list[Document]:
        temp_dir = "/tmp/prompt_enhancer"
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, f"{uuid.uuid4()}_{filename}")
        
        try:
            with open(temp_path, "wb") as f:
                f.write(file_bytes)
            
            return self.load_file(temp_path, filename, session_id)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def extract_text_preview(self, documents: list[Document], max_chars: int = 500) -> str:
        texts = [doc.text for doc in documents if hasattr(doc, "text") and doc.text]
        full_text = " ".join(texts)
        if len(full_text) > max_chars:
            return full_text[:max_chars] + "..."
        return full_text
