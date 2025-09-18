from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class GameCreate(BaseModel):
    white_id: int
    black_id: Optional[int] = None


class GameOut(BaseModel):
    id: int
    white_id: int
    black_id: Optional[int]

    fen: str
    pgn: str
    result: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MoveRequest(BaseModel):
    move: str  # hod v UCI formate (primer: "e2e4")


class GameState(BaseModel):
    fen: str
    pgn: str
    game_over: bool
    result: str | None = None
