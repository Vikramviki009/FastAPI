from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
SQL_ALCHEMY_DATABASE_URL='postgresql+psycopg2://postgres:Manvik@localhost:5432/fastapi_todo_application'
# SQL_ALCHEMY_DATABASE_URL='sqlite:///./mytodosapp.db'
engine=create_engine(SQL_ALCHEMY_DATABASE_URL, connect_args={})

SessionLocal=sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base=declarative_base()