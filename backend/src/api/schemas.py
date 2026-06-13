from pydantic import BaseModel
from typing import List, Optional


class FileInfo(BaseModel):
    filename: str
    file_type: str  # "pdf", "md", "txt"
    size_bytes: int
    session_id: str


class EnhanceRequest(BaseModel):
    session_id: str
    raw_prompt: str
    user_context: Optional[str] = None


class EnhanceResponse(BaseModel):
    session_id: str
    original_prompt: str
    enhanced_prompt: str
    technique_used: str
    technique_reason: str
    reviewer_score: float
    iterations: int
    context_used: bool


class UploadResponse(BaseModel):
    session_id: str
    files_uploaded: List[FileInfo]
    message: str


class SessionHistory(BaseModel):
    session_id: str
    turns: List[dict]
    files: List[str]


class ErrorResponse(BaseModel):
    error: str
    detail: str
    status_code: int
