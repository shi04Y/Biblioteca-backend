from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from database import get_db
from schemas import AdminLogin, Token
from crud import authenticate_admin, get_admin, create_admin
from auth import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from dotenv import load_dotenv
import os

load_dotenv()

router = APIRouter(prefix="/api/auth", tags=["auth"])

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

@router.post("/login", response_model=Token)
def login(admin_login: AdminLogin, db: Session = Depends(get_db)):
    # Verificar si el admin existe, si no, crear uno con las credenciales por defecto
    admin = get_admin(db, admin_login.username)
    if not admin and admin_login.username == ADMIN_USERNAME and admin_login.password == ADMIN_PASSWORD:
        admin = create_admin(db, ADMIN_USERNAME, ADMIN_PASSWORD)
    
    admin = authenticate_admin(db, admin_login.username, admin_login.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": admin.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}
