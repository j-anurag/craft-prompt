from typing import Optional
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core import Document
from src.utils.config_loader import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Chunker:
    def __init__(self):
        config = get_config()
        chunk_size = config.get("ingestion", {}).get("chunk_size", 512)
        chunk_overlap = config.get("ingestion", {}).get("chunk_overlap", 64)

        self.splitter = SentenceSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

    def chunk_documents(self, documents: list[Document]) -> list[Document]:
        chunks = []
        nodes = self.splitter.get_nodes_from_documents(documents)

        for i, node in enumerate(nodes):
            chunk_doc = Document(
                text=node.text,
                metadata=node.metadata.copy() if node.metadata else {}
            )
            chunk_doc.metadata["chunk_index"] = i
            chunks.append(chunk_doc)

        logger.info(
            f"Chunked {len(documents)} documents into {len(chunks)} chunks")
        return chunks

    def chunk_text(self, text: str, metadata: Optional[dict] = None) -> list[Document]:
        if metadata is None:
            metadata = {}

        doc = Document(text=text, metadata=metadata)
        return self.chunk_documents([doc])
