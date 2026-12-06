from datetime import datetime
from pydantic import BaseModel

class UserRegister(BaseModel):
    email: str
    password: str
    full_name: str | None = None

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str

# Формуляр за създаване на нова тетрадка от потребителя
class NotebookCreate(BaseModel):
    title: str
    description: str | None = None

# Формуляр за това как сървърът връща тетрадката обратно към сайта
class NotebookResponse(BaseModel):
    id: int
    title: str
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
