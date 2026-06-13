from fastapi import Request
from starlette.responses import JSONResponse
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(
        f"Request completed: {request.method} {request.url.path} - Status: {response.status_code}")
    return response


async def validate_content_type(request: Request, call_next):
    if request.method == "POST" and request.url.path == "/upload":
        content_type = request.headers.get("content-type", "")
        if not content_type.startswith("multipart/form-data"):
            return JSONResponse(
                status_code=415,
                content={
                    "detail": "Unsupported media type. Expected multipart/form-data"}
            )
    return await call_next(request)
