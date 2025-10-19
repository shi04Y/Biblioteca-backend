"""
Script para inicializar la base de datos con datos de ejemplo
Ejecutar: python init_db.py
"""

from database import engine, SessionLocal, Base
from models import Admin
from crud import create_admin
from dotenv import load_dotenv
import os

load_dotenv()

def init_db():
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)
    print("✓ Tablas de base de datos creadas")
    
    # Crear admin por defecto
    db = SessionLocal()
    admin_username = os.getenv("ADMIN_USERNAME", "admin")
    admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
    
    existing_admin = db.query(Admin).filter(Admin.username == admin_username).first()
    if not existing_admin:
        create_admin(db, admin_username, admin_password)
        print(f"✓ Admin creado: {admin_username}")
    else:
        print(f"✓ Admin ya existe: {admin_username}")
    
    db.close()
    print("\n✓ Base de datos inicializada correctamente")
    print(f"  Usuario: {admin_username}")
    print(f"  Contraseña: {admin_password}")

if __name__ == "__main__":
    init_db()
