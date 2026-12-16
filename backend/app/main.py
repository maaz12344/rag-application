from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router

app = FastAPI(
    title=settings.APP_NAME,
    description="Document-based Retrieval Augmented Generation API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    documents_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    chat_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to the RAG Application API",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
    }
