# app/api/routers/game.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.game import GameCreate as GameStart
from app.schemas.game import GameOut, GameState, MoveRequest
from app.services.game_service import GameService

router = APIRouter(prefix="/game", tags=["Game"])
game_service = GameService()


@router.post("/start", response_model=GameOut)
def start_new_game(req: GameStart, db: Session = Depends(get_db)):
    """Стартует новую игру и возвращает ее данные."""
    game = game_service.start_new_game(db, req.player_id)
    return game


@router.post("/{game_id}/move", response_model=GameState)
def make_move(game_id: int, req: MoveRequest, db: Session = Depends(get_db)):
    """Делает ход в конкретной игре."""
    game_state = game_service.make_move(db, game_id, req.move)
    if not game_state:
        raise HTTPException(status_code=400, detail="Неверный ход или игра не найдена.")
    return game_state


@router.get("/{game_id}/state", response_model=GameState)
def get_game_state(game_id: int, db: Session = Depends(get_db)):
    """Получает состояние игры по ID."""
    game_state = game_service.get_game_state(db, game_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Игра не найдена.")
    return game_state


@router.post("/{game_id}/resign", response_model=GameState)
def resign_game(game_id: int, db: Session = Depends(get_db)):
    """Игрок сдается."""
    game_state = game_service.resign_game(db, game_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Игра не найдена.")
    return game_state
