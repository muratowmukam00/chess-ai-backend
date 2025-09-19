from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from app.core.config import settings

SQLALCHEMY_DATABASE_URL: str = settings.DATABASE_URL

engine = create_async_engine(SQLALCHEMY_DATABASE_URL, echo=True)

AsyncSessionLocal = async_sessionmaker(engine, autocommit=False, autoflush=False)

Base = declarative_base()


from app.db.models.game import Game
from app.db.models.user import User
