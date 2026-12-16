from sqlalchemy import ForeignKey
from sqlalchemy import Enum as SqlEnum
import enum
from sqlalchemy import Boolean
from sqlalchemy import String
from sqlalchemy import Integer
from sqlalchemy import Column
from database import Base

class UserRole(str, enum.Enum):
    USER="user"
    ADMIN="admin"

class Users(Base):
    __tablename__="users"

    id=Column(Integer, primary_key=True, index=True)
    email=Column(String, unique=True, nullable=False)
    username=Column(String, unique=True, nullable=False)
    first_name=Column(String, nullable=False)
    last_name=Column(String)
    hashed_password=Column(String)
    is_active=Column(Boolean, default=True)
    role=Column(SqlEnum(UserRole), default=UserRole.USER, nullable=False)
    phone_number=Column(String, nullable=True)

class Todos(Base):
    __tablename__="todos"

    id = Column(Integer, primary_key=True, index=True)
    title= Column(String)
    description=Column(String)
    priority=Column(Integer)
    complete=Column(Boolean, default=False)
    owner_id=Column(Integer, ForeignKey("users.id"))