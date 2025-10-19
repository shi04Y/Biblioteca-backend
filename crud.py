from sqlalchemy.orm import Session
from models import Book, Admin
from schemas import BookCreate, BookUpdate
from auth import get_password_hash, verify_password
from typing import Optional

# Operaciones de Libros
def get_books(db: Session):
    return db.query(Book).all()

def get_book(db: Session, book_id: int):
    return db.query(Book).filter(Book.id == book_id).first()

def create_book(db: Session, book: BookCreate, pdf_path: str, cover_path: Optional[str] = None):
    db_book = Book(
        title=book.title,
        author=book.author,
        description=book.description,
        pdf_path=pdf_path,
        cover_path=cover_path
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def update_book(db: Session, book_id: int, book: BookUpdate, cover_path: Optional[str] = None):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        return None
    
    if book.title:
        db_book.title = book.title
    if book.author:
        db_book.author = book.author
    if book.description:
        db_book.description = book.description
    if cover_path:
        db_book.cover_path = cover_path
    
    db.commit()
    db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if db_book:
        db.delete(db_book)
        db.commit()
    return db_book

# Operaciones de Admin
def get_admin(db: Session, username: str):
    return db.query(Admin).filter(Admin.username == username).first()

def create_admin(db: Session, username: str, password: str):
    hashed_password = get_password_hash(password)
    db_admin = Admin(username=username, hashed_password=hashed_password)
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

def authenticate_admin(db: Session, username: str, password: str):
    admin = get_admin(db, username)
    if not admin:
        return False
    if not verify_password(password, admin.hashed_password):
        return False
    return admin
