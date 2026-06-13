from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List, Optional
from src.ingestion.file_loader import FileLoader
from src.ingestion.chunker import Chunker
from src.vectorstore.chroma_store import ChromaStore
from src.memory.session_store import session_store
from src.api.schemas import UploadResponse, FileInfo
from src.utils.helpers import is_supported_file, get_file_extension
from src.utils.logger import get_logger
from src.utils.config_loader import get_config
from datetime import datetime

router = APIRouter()
logger = get_logger(__name__)

@router.post("/upload", response_model=UploadResponse)
async def upload_files(
    files: List[UploadFile] = File(...),
    session_id: str = Form(...)
):
    try:
        if not session_id or session_id == "new":
            session_id = session_store.create_session()
        else:
            if not session_store.get_session(session_id):
                session_store.sessions[session_id] = {
                    "session_id": session_id,
                    "created_at": datetime.utcnow(),
                    "last_active": datetime.utcnow(),
                    "history": [],
                    "files": [],
                    "context_summary": ""
                }
                logger.info(f"Created session {session_id} on upload")

        config = get_config()
        supported_formats = config.get("ingestion", {}).get("supported_formats", ["pdf", "md", "txt"])
        max_file_size_mb = config.get("ingestion", {}).get("max_file_size_mb", 10)
        max_bytes = max_file_size_mb * 1024 * 1024
        
        uploaded_files = []
        loader = FileLoader()
        chunker = Chunker()
        chroma = ChromaStore()
        
        for file in files:
            filename = file.filename
            
            if not is_supported_file(filename, supported_formats):
                logger.warning(f"Skipping unsupported file {filename}")
                continue
                
            file_bytes = await file.read()
            if len(file_bytes) > max_bytes:
                logger.warning(f"Skipping file {filename} exceeding {max_file_size_mb}MB limit")
                continue
                
            documents = loader.load_bytes(file_bytes, filename, session_id)
            chunks = chunker.chunk_documents(documents)
            
            if chunks:
                chroma.add_documents(chunks, session_id)
                session_store.add_file(session_id, filename)
                
                uploaded_files.append(FileInfo(
                    filename=filename,
                    file_type=get_file_extension(filename),
                    size_bytes=len(file_bytes),
                    session_id=session_id
                ))
                
        return UploadResponse(
            session_id=session_id,
            files_uploaded=uploaded_files,
            message=f"Successfully ingested {len(uploaded_files)} file(s) into session {session_id}"
        )
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

from src.api.schemas import EnhanceRequest, EnhanceResponse, SessionHistory
from src.graph.pipeline import run_pipeline

@router.post("/enhance", response_model=EnhanceResponse)
async def enhance_prompt(request: EnhanceRequest):
    try:
        session_id = request.session_id
        if not session_id or session_id == "new":
            session_id = session_store.create_session()
        elif not session_store.get_session(session_id):
            session_store.sessions[session_id] = {
                "session_id": session_id,
                "created_at": datetime.utcnow(),
                "last_active": datetime.utcnow(),
                "history": [],
                "files": [],
                "context_summary": ""
            }
            logger.info(f"Created session {session_id} on enhance")
            
        history_text = session_store.get_history_text(session_id)
        history_list = [{"role": "system", "content": history_text}] if history_text else []
        
        initial_state = {
            "session_id": session_id,
            "raw_prompt": request.raw_prompt,
            "user_context": request.user_context,
            "history": history_list,
            "max_iterations": get_config().get("agents", {}).get("max_review_iterations", 3)
        }
        
        result = run_pipeline(initial_state)
        
        if result.get("error") is not None:
            raise HTTPException(status_code=500, detail=result["error"])
            
        return EnhanceResponse(
            session_id=session_id,
            original_prompt=request.raw_prompt,
            enhanced_prompt=result.get("final_prompt", ""),
            technique_used=result.get("selected_technique", ""),
            technique_reason=result.get("technique_reason", ""),
            reviewer_score=result.get("reviewer_score") or 0.0,
            iterations=result.get("iteration_count", 1),
            context_used=bool(result.get("context_used", False))
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Enhance failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/session/{session_id}", response_model=SessionHistory)
async def get_session(session_id: str):
    session = session_store.get_full_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    return SessionHistory(
        session_id=session_id,
        turns=session.get("history", []),
        files=session.get("files", [])
    )

@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    ChromaStore().delete_session(session_id)
    deleted = session_store.delete_session(session_id)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found in store")
        
    return {"message": "Session deleted", "session_id": session_id}
