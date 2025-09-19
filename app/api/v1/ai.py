from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai_service import AIService
from app.core.database import get_db
from app.schemas.game import GameState

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/{game_id}/move", response_model=GameState)
async def make_ai_move(game_id: int, db: AsyncSession = Depends(get_db)):
    """
    Делает ход за AI в существующей игре.
    """
    state = await AIService.make_ai_move(db, game_id)
    if not state:
        raise HTTPException(status_code=400, detail="AI cannot make a move (game over or not found)")
    return state
