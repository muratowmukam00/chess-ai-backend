from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db as get_async_db
from app.schemas.game import GameCreate as GameStart
from app.schemas.game import GameOut, GameState, MoveRequest
from app.services.ai_service import AIService
from app.services.game_service import GameService

router = APIRouter(prefix="/game", tags=["Game"])
game_service = GameService()


@router.post("/start", response_model=GameOut)
async def start_new_game(req: GameStart, db: AsyncSession = Depends(get_async_db)):
    game = await game_service.start_new_game(db, req.white_id)
    return game


@router.post("/{game_id}/move", response_model=GameState)
async def make_move(
    game_id: int, req: MoveRequest, db: AsyncSession = Depends(get_async_db)
):
    game_state = await game_service.make_move(db, game_id, req.move)
    if not game_state:
        raise HTTPException(status_code=400, detail="Invalid move or game not found.")
    return game_state


@router.post("/{game_id}/ai-move", response_model=GameState)
async def make_ai_move(game_id: int, db: AsyncSession = Depends(get_async_db)):
    """
    Make a move for AI player using the configured agent.
    """
    state = await AIService.make_ai_move(db, game_id)
    if not state:
        raise HTTPException(
            status_code=400, detail="AI move not possible or game not found"
        )
    return state


@router.get("/{game_id}/state", response_model=GameState)
async def get_game_state(game_id: int, db: AsyncSession = Depends(get_async_db)):
    game_state = await game_service.get_game_state(db, game_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Игра не найдена.")
    return game_state


@router.post("/{game_id}/resign", response_model=GameState)
async def resign_game(game_id: int, db: AsyncSession = Depends(get_async_db)):
    game_state = await game_service.resign_game(db, game_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Игра не найдена.")
    return game_state
