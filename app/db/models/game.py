from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.db.base import Base


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    white_id = Column(Integer, ForeignKey("users.id"))
    black_id = Column(Integer, ForeignKey("users.id"))
    fen = Column(String, default="startpos")  # шахматная позиция в FEN
    pgn = Column(String, default="")
    result = Column(String, nullable=True)  # например "1-0", "0-1", "1/2-1/2"
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )

    white = relationship("User", foreign_keys=[white_id])
    black = relationship("User", foreign_keys=[black_id])
