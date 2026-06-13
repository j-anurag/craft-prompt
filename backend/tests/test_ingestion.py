import os
import pytest
from llama_index.core import Document
from fpdf import FPDF
from src.ingestion.file_loader import FileLoader
from src.ingestion.chunker import Chunker
from src.vectorstore.chroma_store import ChromaStore
from src.memory.session_store import SessionStore, session_store

def test_file_loader_pdf():
    pdf_path = "/tmp/test.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Hello this is a PDF test.", ln=1, align="C")
    pdf.output(pdf_path)
    
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()
        
    loader = FileLoader()
    docs = loader.load_bytes(pdf_bytes, "test.pdf", "session_123")
    
    assert len(docs) > 0
    assert docs[0].metadata["file_type"] == "pdf"
    assert "Hello this is a PDF test" in docs[0].text

def test_file_loader_markdown():
    loader = FileLoader()
    md_content = "# Hello\nThis is a test."
    md_bytes = md_content.encode("utf-8")
    
    docs = loader.load_bytes(md_bytes, "test.md", "session_123")
    assert len(docs) == 1
    assert "Hello" in docs[0].text
    assert "This is a test" in docs[0].text
    assert docs[0].metadata["file_type"] == "md"

def test_chunker():
    long_text = "word " * 1000
    docs = [
        Document(text=long_text, metadata={"filename": "1.txt"}),
        Document(text=long_text, metadata={"filename": "2.txt"}),
        Document(text=long_text, metadata={"filename": "3.txt"})
    ]
    
    chunker = Chunker()
    chunks = chunker.chunk_documents(docs)
    
    assert len(chunks) > len(docs)
    for i, chunk in enumerate(chunks):
        assert "chunk_index" in chunk.metadata

def test_chroma_store():
    store = ChromaStore()
    session_id = "test_session_001"
    
    store.delete_session(session_id)
    
    docs = [
        Document(text="Machine learning is fascinating.", metadata={"filename": "doc1.txt", "chunk_index": 0, "session_id": session_id}),
        Document(text="The sky is blue today.", metadata={"filename": "doc2.txt", "chunk_index": 0, "session_id": session_id}),
        Document(text="Vectors are mathematical entities.", metadata={"filename": "doc3.txt", "chunk_index": 0, "session_id": session_id})
    ]
    
    count = store.add_documents(docs, session_id)
    assert count == 3
    
    results = store.query("math entities", session_id, n_results=1)
    assert len(results) > 0
    assert "Vectors are mathematical entities." in results[0]
    
    files = store.get_session_files(session_id)
    assert "doc1.txt" in files
    
    success = store.delete_session(session_id)
    assert success is True
    assert store.delete_session(session_id) is False

def test_session_store():
    sid = session_store.create_session()
    
    session_store.add_turn(sid, "user", "Hello")
    session_store.add_turn(sid, "assistant", "Hi there!")
    session_store.add_turn(sid, "user", "How are you?")
    
    history = session_store.get_history_text(sid)
    assert "User: Hello" in history
    assert "Assistant: Hi there!" in history
    assert "User: How are you?" in history
    
    session_store.add_file(sid, "test_file.txt")
    session = session_store.get_session(sid)
    assert "test_file.txt" in session["files"]
