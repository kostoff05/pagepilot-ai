from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
import ollama

from app.database import get_db
from app.auth import router as auth_router
from app.notebooks import router as notebooks_router
from app.sources import router as sources_router

app = FastAPI(
    title="PagePilot AI API",
    description="Локален академичен асистент с RAG и собствени PyTorch модели",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(notebooks_router)
app.include_router(sources_router)

@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    models_resp = ollama.list()
    raw_models = getattr(models_resp, "models", None) or models_resp.get("models", [])
    model_names = [getattr(m, "model", None) or m.get("name", "") for m in raw_models]

    return {
        "status": "ok",
        "database": "PostgreSQL + pgvector свързани успешно",
        "ollama_models": model_names
    }
