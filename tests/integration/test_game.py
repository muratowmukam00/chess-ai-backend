import pytest
from app.services.game_service import GameService
from app.db.models.game import Game
from unittest.mock import AsyncMock

# Валидный начальный FEN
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
async def test_make_move_after_game_over(client, test_user):
    resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = resp.json()["id"]

    # Завершим игру через resign
    await client.post(f"/game/{game_id}/resign")

    move_resp = await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})
    assert move_resp.status_code == 400
    assert move_resp.json()["detail"] == "Invalid move or game not found."

@pytest.mark.asyncio
async def test_ai_move_after_game_over(client, test_user):
    resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = resp.json()["id"]

    await client.post(f"/game/{game_id}/resign")

    ai_resp = await client.post(f"/game/{game_id}/ai-move")
    assert ai_resp.status_code == 400
    assert ai_resp.json()["detail"] == "AI move not possible or game not found"
