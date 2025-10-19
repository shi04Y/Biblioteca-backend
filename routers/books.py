from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
from schemas import BookCreate, BookResponse, BookUpdate
from crud import get_books, get_book, create_book, update_book, delete_book
from auth import verify_token
from pathlib import Path
from PIL import Image
import os
import shutil

router = APIRouter(prefix="/api/books", tags=["books"])

UPLOAD_DIR = Path("uploads")
COVERS_DIR = UPLOAD_DIR / "covers"
PDFS_DIR = UPLOAD_DIR / "pdfs"

# Crear directorios si no existen
COVERS_DIR.mkdir(parents=True, exist_ok=True)
PDFS_DIR.mkdir(parents=True, exist_ok=True)

# Rutas públicas (sin autenticación)
@router.get("/", response_model=list[BookResponse])
def list_books(db: Session = Depends(get_db)):
    """Obtener todos los libros publicados"""
    return get_books(db)

@router.get("/{book_id}", response_model=BookResponse)
def get_book_detail(book_id: int, db: Session = Depends(get_db)):
    """Obtener detalles de un libro específico"""
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return book

@router.get("/{book_id}/download")
def download_book(book_id: int, db: Session = Depends(get_db)):
    """Descargar PDF del libro"""
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    pdf_path = Path(book.pdf_path)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Archivo PDF no encontrado")
    
    return FileResponse(
        path=pdf_path,
        filename=f"{book.title}.pdf",
        media_type="application/pdf"
    )

# Rutas protegidas (requieren autenticación)
@router.post("/", response_model=BookResponse)
def create_new_book(
    title: str = Form(...),
    author: str = Form(...),
    description: str = Form(default=""),
    pdf_file: UploadFile = File(...),
    cover_file: UploadFile = File(None),
    username: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Crear un nuevo libro (requiere autenticación)"""
    
    # Guardar PDF
    pdf_filename = f"{title.replace(' ', '_')}_{pdf_file.filename}"
    pdf_path = PDFS_DIR / pdf_filename
    
    with open(pdf_path, "wb") as buffer:
        shutil.copyfileobj(pdf_file.file, buffer)
    
    # Guardar portada si existe
    cover_path = None
    if cover_file:
        try:
            cover_filename = f"{title.replace(' ', '_')}_cover.jpg"
            cover_path_full = COVERS_DIR / cover_filename
            
            image = Image.open(cover_file.file)
            image.thumbnail((300, 450))
            image.save(cover_path_full, "JPEG")
            
            cover_path = str(cover_path_full)
        except Exception as e:
            print(f"Error al procesar imagen: {e}")
    
    book_create = BookCreate(title=title, author=author, description=description)
    book = create_book(db, book_create, str(pdf_path), cover_path)
    
    return book

@router.put("/{book_id}", response_model=BookResponse)
def update_existing_book(
    book_id: int,
    title: str = Form(None),
    author: str = Form(None),
    description: str = Form(None),
    cover_file: UploadFile = File(None),
    username: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Actualizar un libro (requiere autenticación)"""
    
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    cover_path = None
    if cover_file:
        try:
            cover_filename = f"book_{book_id}_cover.jpg"
            cover_path_full = COVERS_DIR / cover_filename
            
            image = Image.open(cover_file.file)
            image.thumbnail((300, 450))
            image.save(cover_path_full, "JPEG")
            
            cover_path = str(cover_path_full)
        except Exception as e:
            print(f"Error al procesar imagen: {e}")
    
    book_update = BookUpdate(title=title, author=author, description=description)
    updated_book = update_book(db, book_id, book_update, cover_path)
    
    return updated_book

@router.delete("/{book_id}")
def delete_existing_book(
    book_id: int,
    username: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Eliminar un libro (requiere autenticación)"""
    
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    # Eliminar archivos
    if book.pdf_path and Path(book.pdf_path).exists():
        Path(book.pdf_path).unlink()
    
    if book.cover_path and Path(book.cover_path).exists():
        Path(book.cover_path).unlink()
    
    delete_book(db, book_id)
    
    return {"message": "Libro eliminado correctamente"}
