import os
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

SQL_ALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:Manvik@localhost:5432/fastapi_todo_application",
)

# Normalize Render/Neon URLs to explicitly use psycopg2
if SQL_ALCHEMY_DATABASE_URL.startswith("postgres://"):
    SQL_ALCHEMY_DATABASE_URL = SQL_ALCHEMY_DATABASE_URL.replace(
        "postgres://", "postgresql+psycopg2://", 1
    )
elif SQL_ALCHEMY_DATABASE_URL.startswith("postgresql://"):
    SQL_ALCHEMY_DATABASE_URL = SQL_ALCHEMY_DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg2://", 1
    )

connect_args = (
    {"check_same_thread": False}
    if SQL_ALCHEMY_DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(SQL_ALCHEMY_DATABASE_URL, connect_args=connect_args)

SessionLocal=sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base=declarative_base()