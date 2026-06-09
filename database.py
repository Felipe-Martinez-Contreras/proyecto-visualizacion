# database.py
# Configuración central de SQLAlchemy.
# Todos los modelos y scripts importan desde aquí.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Base de datos SQLite local (se crea automáticamente al ejecutar seed.py)
DATABASE_URL = "sqlite:///proyecto.db"

# Motor de conexión
engine = create_engine(DATABASE_URL, echo=False)

# Fábrica de sesiones para consultas
SessionLocal = sessionmaker(bind=engine)

# Clase base de la que heredan todos los modelos ORM
Base = declarative_base()