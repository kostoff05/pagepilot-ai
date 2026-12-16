import fitz
from pptx import Presentation
from docx import Document
import ollama


def extract_pdf(file_path: str) -> list[dict]:
    doc = fitz.open(file_path)
    pages = []
    for page_num in range(len(doc)):
        text = doc[page_num].get_text("text").strip()
        if text:
            pages.append({
                "page_or_slide": f"Стр. {page_num + 1}",
                "text": text
            })
    return pages


def extract_pptx(file_path: str) -> list[dict]:
    prs = Presentation(file_path)
    slides = []
    for idx, slide in enumerate(prs.slides, start=1):
        slide_texts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                slide_texts.append(shape.text.strip())
        if slide_texts:
            slides.append({
                "page_or_slide": f"Слайд {idx}",
                "text": "\n".join(slide_texts)
            })
    return slides


def extract_docx(file_path: str) -> list[dict]:
    doc = Document(file_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    if not paragraphs:
        return []
    return [{
        "page_or_slide": "Документ",
        "text": "\n".join(paragraphs)
    }]


def extract_image(file_path: str) -> list[dict]:
    response = ollama.chat(
        model="minicpm-v",
        messages=[{
            "role": "user",
            "content": "Извлечи целия текст от тази снимка точно както е написан. Ако има формули, таблици или схеми, опиши ги ясно на езика на изображението без излишни коментари.",
            "images": [file_path]
        }]
    )
    text = response.message.content.strip()
    if not text:
        return []
    return [{
        "page_or_slide": "Снимка",
        "text": text
    }]


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def get_embedding(text: str) -> list[float]:
    response = ollama.embed(model="bge-m3", input=text)
    return response.embeddings[0]
