from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, Text
from config import DATABASE_URL


BASE = declarative_base()
engine = create_async_engine(DATABASE_URL, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class User(BASE):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    username = Column(String(100))
    Text = Column(Text)

class text(BASE):  
    __tablename__ = 'text'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    text = Column(Text)