import os
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from src.utils.config_loader import get_config
from src.utils.logger import get_logger
from llama_index.core import Document

logger = get_logger(__name__)

class ChromaStore:
    def __init__(self):
        config = get_config()
        self.persist_dir = config["vectorstore"]["persist_dir"]
        self.collection_name = config["vectorstore"]["collection_name"]
        
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        if not os.path.isabs(self.persist_dir):
            self.persist_dir = os.path.join(base_dir, self.persist_dir)
            
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.embedding_fn = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_fn
        )
        
        logger.info(f"ChromaDB initialized at {self.persist_dir}")

    def add_documents(self, documents: list[Document], session_id: str) -> int:
        ids = []
        texts = []
        metadatas = []
        
        for doc in documents:
            filename = doc.metadata.get("filename", "unknown")
            chunk_index = doc.metadata.get("chunk_index", 0)
            
            doc_id = f"{session_id}_{filename}_{chunk_index}"
            
            ids.append(doc_id)
            texts.append(doc.text)
            
            safe_metadata = {}
            for k, v in doc.metadata.items():
                if isinstance(v, (str, int, float, bool)):
                    safe_metadata[k] = v
                else:
                    safe_metadata[k] = str(v)
                    
            metadatas.append(safe_metadata)
            
        if not ids:
            return 0
            
        self.collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas
        )
        
        logger.info(f"Added/upserted {len(ids)} documents for session {session_id}")
        return len(ids)

    def query(self, query_text: str, session_id: str, n_results: int = 5) -> list[str]:
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where={"session_id": session_id}
        )
        
        documents = results.get("documents", [[]])
        
        if not documents or not documents[0]:
            logger.info(f"Query returned 0 results for session {session_id}")
            return []
            
        logger.info(f"Query returned {len(documents[0])} results for session {session_id}")
        return documents[0]

    def delete_session(self, session_id: str) -> bool:
        existing = self.collection.get(
            where={"session_id": session_id},
            include=["metadatas"]
        )
        
        if not existing or not existing.get("ids"):
            logger.info(f"No documents found to delete for session {session_id}")
            return False
            
        self.collection.delete(
            where={"session_id": session_id}
        )
        
        logger.info(f"Deleted documents for session {session_id}")
        return True

    def get_session_files(self, session_id: str) -> list[str]:
        results = self.collection.get(
            where={"session_id": session_id},
            include=["metadatas"]
        )
        
        metadatas = results.get("metadatas", [])
        if not metadatas:
            return []
            
        filenames = set()
        for meta in metadatas:
            if "filename" in meta:
                filenames.add(meta["filename"])
        return list(filenames)

    def has_session_data(self, session_id: str) -> bool:
        """Returns True if any documents exist for this session."""
        try:
            results = self.collection.get(
                where={"session_id": session_id},
                limit=1
            )
            return len(results.get("documents", [])) > 0
        except Exception:
            return False
