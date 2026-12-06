from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Notebook
from app.schemas import NotebookCreate, NotebookResponse
from app.auth import get_current_user

# Всички маршрути тук започват с /api/notebooks
router = APIRouter(prefix="/api/notebooks", tags=["Notebooks"])

# 1. Създаване на нова тетрадка
@router.post("/", response_model=NotebookResponse)
def create_notebook(
    data: NotebookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_notebook = Notebook(
        user_id=current_user.id,  # Заключваме тетрадката към логнатия потребител
        title=data.title,
        description=data.description
    )
    db.add(new_notebook)
    db.commit()
    db.refresh(new_notebook)
    return new_notebook

# 2. Списък с всички МОИ тетрадки
@router.get("/", response_model=list[NotebookResponse])
def list_my_notebooks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Филтрираме строго по user_id == current_user.id
    return db.query(Notebook).filter(Notebook.user_id == current_user.id).all()

# 3. Изтриване на конкретна тетрадка
@router.delete("/{notebook_id}")
def delete_notebook(
    notebook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notebook = db.query(Notebook).filter(
        Notebook.id == notebook_id,
        Notebook.user_id == current_user.id
    ).first()

    if not notebook:
        raise HTTPException(status_code=404, detail="Тетрадката не е намерена")

    db.delete(notebook)
    db.commit()
    return {"message": "Тетрадката е изтрита успешно"}
