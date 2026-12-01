
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_chat import router as chat_router
from app.api.routes_upload import router as upload_router
from app.api.routes_feedback import router as feedback_router


app = FastAPI(
    title="AI Customer Support Knowledge Bot",
    description="RAG-powered customer support assistant using Groq and ChromaDB",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(feedback_router)


@app.get("/")
async def home():
    return {
        "message": "AI Customer Support Knowledge Bot is running!",
        "status": "success"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }
