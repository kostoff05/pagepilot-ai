import os
import shutil
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Notebook, Source, DocumentChunk
from app.auth import get_current_user
from app.ingestion import (
    extract_pdf,
    extract_pptx,
    extract_docx,
    extract_image,
    chunk_text,
    get_embedding,
)

router = APIRouter(prefix="/api/notebooks/{notebook_id}/sources", tags=["Sources"])

UPLOAD_DIR = "uploads"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


@router.post("/upload")
def upload_source(
    notebook_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Проверяваме дали тетрадката съществува и е на текущия потребител
    notebook = db.query(Notebook).filter(
        Notebook.id == notebook_id,
        Notebook.user_id == current_user.id,
    ).first()
    if not notebook:
        raise HTTPException(status_code=404, detail="Тетрадката не е намерена")

    # 2. Взимаме името и разширението на файла (напр. ".pdf" с малки букви)
    original_filename = file.filename or "document"
    ext = os.path.splitext(original_filename)[1].lower()

    # 3. Правим уникално име на диска, за да не се презаписват файлове с еднакво име
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    stored_filename = f"{uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, stored_filename)

    # Записваме качения файл на диска
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 4. Създаваме запис в таблицата sources
    new_source = Source(
        notebook_id=notebook.id,
        filename=original_filename,
        file_type=ext.lstrip(".") or "unknown",
        file_path=file_path,
    )
    db.add(new_source)
    db.commit()
    db.refresh(new_source)

    # 5. Извличаме текста според типа файл
    if ext == ".pdf":
        sections = extract_pdf(file_path)
    elif ext == ".pptx":
        sections = extract_pptx(file_path)
    elif ext == ".docx":
        sections = extract_docx(file_path)
    elif ext in IMAGE_EXTENSIONS:
        sections = extract_image(file_path)
    else:
        raise HTTPException(status_code=400, detail=f"Неподдържан формат на файл: {ext}")

    # 6. Режем всяко извлечено парче, правим му вектор и го записваме в document_chunks
    chunks_saved = 0
    for section in sections:
        text_chunks = chunk_text(section["text"])
        for piece in text_chunks:
            vector = get_embedding(piece)
            db_chunk = DocumentChunk(
                source_id=new_source.id,
                notebook_id=notebook.id,
                content=piece,
                page_or_slide=section["page_or_slide"],
                embedding=vector,
            )
            db.add(db_chunk)
            chunks_saved += 1

    db.commit()

    return {
        "source_id": new_source.id,
        "filename": new_source.filename,
        "file_type": new_source.file_type,
        "chunks_saved": chunks_saved,
    }