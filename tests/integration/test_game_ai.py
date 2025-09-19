# tests/test_game_api.py
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_start_new_game(client, test_user):
    resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    assert resp.status_code == 200
    data = resp.json()
    assert data["white_id"] == test_user["id"]
    assert data["fen"]  # başlangyç FEN bar bolmaly
    assert data["pgn"] == ""


@pytest.mark.asyncio
async def test_make_valid_and_invalid_move(client, test_user):
    # başla täze oýun
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = start_resp.json()["id"]

    # dogry hereket (e2e4)
    move_resp = await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})
    assert move_resp.status_code == 200
    state = move_resp.json()
    assert "fen" in state
    assert "e2e4" in state["pgn"]

    # nädogry hereket (e7e5 däl ýerden öň çykmak)
    bad_resp = await client.post(f"/game/{game_id}/move", json={"move": "e7e9"})
    assert bad_resp.status_code == 400


@pytest.mark.asyncio
async def test_ai_move(client, test_user):
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = start_resp.json()["id"]

    # ilki adam hereket etmeli, soň AI
    await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})

    resp = await client.post(f"/game/{game_id}/ai-move")
    assert resp.status_code == 200
    data = resp.json()
    assert data["pgn"]  # PGN boş bolmaly däl
    assert data["fen"]


@pytest.mark.asyncio
async def test_get_game_state_and_resign(client, test_user):
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = start_resp.json()["id"]

    # ýagdaý soramak
    state_resp = await client.get(f"/game/{game_id}/state")
    assert state_resp.status_code == 200
    state = state_resp.json()
    assert state["fen"]
    assert state["pgn"] == ""

    # resign
    resign_resp = await client.post(f"/game/{game_id}/resign")
    assert resign_resp.status_code == 200
    resigned = resign_resp.json()
    assert resigned["game_over"] is True
    assert resigned["result"] in ("1-0", "0-1")
