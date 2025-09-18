import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_start_new_game(client: AsyncClient, test_user):
    response = await client.post("/game/start", json={"white_id": test_user["id"]})
    assert response.status_code == 200
    data = response.json()
    assert data["white_id"] == test_user["id"]
    assert data["black_id"] is None
    assert data["fen"] is not None
    assert data["pgn"] == ""
    assert data["result"] is None
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_make_valid_move(client: AsyncClient, test_user):
    response = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = response.json()["id"]

    move = {"move": "e2e4"}
    move_resp = await client.post(f"/game/{game_id}/move", json=move)
    assert move_resp.status_code == 200
    move_data = move_resp.json()
    assert move_data["pgn"].strip() == "e2e4"
    assert move_data["game_over"] is False


@pytest.mark.asyncio
async def test_make_invalid_move(client: AsyncClient, test_user):
    response = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = response.json()["id"]

    move = {"move": "e2e5"}
    move_resp = await client.post(f"/game/{game_id}/move", json=move)
    assert move_resp.status_code == 400
    assert move_resp.json()["detail"] == "Неверный ход или игра не найдена."


@pytest.mark.asyncio
async def test_get_game_state(client: AsyncClient, test_user):
    response = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = response.json()["id"]

    await client.post(f"/game/{game_id}/move", json={"move": "g1f3"})

    state_resp = await client.get(f"/game/{game_id}/state")
    assert state_resp.status_code == 200
    state_data = state_resp.json()
    assert "fen" in state_data
    assert "pgn" in state_data
    assert state_data["pgn"].strip() == "g1f3"
    assert state_data["game_over"] is False


@pytest.mark.asyncio
async def test_resign_game(client: AsyncClient, test_user):
    response = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = response.json()["id"]

    resign_resp = await client.post(f"/game/{game_id}/resign")
    assert resign_resp.status_code == 200
    resign_data = resign_resp.json()
    assert resign_data["game_over"] is True
    assert resign_data["result"] in ["0-1", "1-0"]
