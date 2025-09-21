import pytest
from unittest.mock import AsyncMock, patch
import chess
from app.services.ai_service import AIService
from app.db.models.game import Game

@pytest.mark.asyncio
async def test_ai_move_no_game():
    db = AsyncMock()
    db.get.return_value = None

    result = await AIService.make_ai_move(db, 1)
    assert result is None

@pytest.mark.asyncio
async def test_ai_move_game_already_over():
    db = AsyncMock()
    game = Game(fen=chess.STARTING_FEN, result="1-0", pgn="")
    db.get.return_value = game

    result = await AIService.make_ai_move(db, 1)
    assert result is None

@pytest.mark.asyncio
async def test_ai_move_no_legal_moves():
    db = AsyncMock()
    board = chess.Board()
    board.clear()  # убираем все фигуры → нет ходов
    game = Game(fen=board.fen(), result=None, pgn="")
    db.get.return_value = game

    with patch.object(AIService.agent, "select_move", return_value=None):
        result = await AIService.make_ai_move(db, 1)
        assert result is None

@pytest.mark.asyncio
async def test_ai_move_normal_move():
    db = AsyncMock()
    game = Game(fen=chess.STARTING_FEN, result=None, pgn="")
    db.get.return_value = game

    move = chess.Move.from_uci("e2e4")
    with patch.object(AIService.agent, "select_move", return_value=move):
        result = await AIService.make_ai_move(db, 1)

    assert result is not None
    assert result.fen is not None
    assert result.pgn.strip().endswith("e2e4")
