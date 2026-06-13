from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from src.utils.config_loader import get_config
from src.utils.logger import get_logger
from src.api.middleware import log_requests, validate_content_type
from src.api.routes import router

config = get_config()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Prompt Enhancer API starting...")
    logger.info(f"Loaded app: {config['app']['name']}, version: {config['app']['version']}")
    yield
    logger.info("Prompt Enhancer API shutting down...")

app = FastAPI(
    title="Prompt Enhancer API",
    version=config["app"]["version"],
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(BaseHTTPMiddleware, dispatch=log_requests)
app.add_middleware(BaseHTTPMiddleware, dispatch=validate_content_type)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "version": config["app"]["version"],
        "environment": config["app"]["environment"]
    }


app.include_router(router, prefix="/api/v1")
