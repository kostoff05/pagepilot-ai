import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Зареждаме настройките от .env файла
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Създаваме "двигателя" (engine), който поддържа връзката с PostgreSQL
engine = create_engine(DATABASE_URL)

# Фабрика за сесии — всяка уеб заявка отваря своя кратка сесия към базата
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базов клас, от който ще наследяват всички наши таблици
Base = declarative_base()

# Помощна функция за FastAPI, която отваря и безопасно затваря връзката при всяка заявка
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
