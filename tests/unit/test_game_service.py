import pytest
from unittest.mock import AsyncMock
from app.services.game_service import GameService
from app.db.models.game import Game

# Валидный FEN для начальной позиции
STARTING_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

@pytest.mark.asyncio
async def test_make_move_invalid_uci():
    db = AsyncMock()
    game = Game(fen=STARTING_FEN, result=None)
    db.get.return_value = game

    result = await GameService.make_move(db, 1, "invalid")
    assert result is None

@pytest.mark.asyncio
async def test_make_move_after_game_over():
    db = AsyncMock()
    game = Game(fen=STARTING_FEN, result="1-0")
    db.get.return_value = game

    result = await GameService.make_move(db, 1, "e2e4")
    assert result is None

@pytest.mark.asyncio
async def test_get_game_state_none():
    db = AsyncMock()
    db.get.return_value = None
    result = await GameService.get_game_state(db, 1)
    assert result is None

@pytest.mark.asyncio
async def test_resign_game_already_over():
    db = AsyncMock()
    game = Game(fen=STARTING_FEN, result="1-0")
    db.get.return_value = game
    result = await GameService.resign_game(db, 1)
    assert result is None

@pytest.mark.asyncio
async def test_resign_game_white_turn():
    db = AsyncMock()
    game = Game(fen=STARTING_FEN, result=None, pgn="")
    db.get.return_value = game

    result = await GameService.resign_game(db, 1)
    assert result is not None
    assert result.game_over is True
    assert result.result in ("0-1", "1-0")
