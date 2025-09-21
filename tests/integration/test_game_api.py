import pytest


@pytest.mark.asyncio
async def test_start_new_game(client, test_user):
    """Test starting a new game with a user as white"""
    response = await client.post(
        "/game/start",
        json={"white_id": test_user["id"]},
    )
    assert response.status_code == 200
    data = response.json()

    assert data["white_id"] == test_user["id"]
    assert data["fen"].startswith("rnbqkbnr")  # стартовая позиция
    assert data["pgn"] == ""
    assert data["result"] is None


@pytest.mark.asyncio
async def test_make_move(client, test_user):
    """Test making a legal move in an active game"""
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game = start_resp.json()

    move_resp = await client.post(f"/game/{game['id']}/move", json={"move": "e2e4"})
    assert move_resp.status_code == 200
    move_data = move_resp.json()

    assert "e2e4" in move_data["pgn"]
    assert move_data["fen"].startswith("rnbqkbnr")


@pytest.mark.asyncio
async def test_illegal_move(client, test_user):
    """Test making an illegal move should return 400"""
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game = start_resp.json()

    bad_resp = await client.post(
        f"/game/{game['id']}/move", json={"move": "e9e5"}  # невозможный ход
    )
    assert bad_resp.status_code == 400
    data = bad_resp.json()
    assert "Invalid move" in data["detail"]


@pytest.mark.asyncio
async def test_ai_move(client, test_user):
    """Test AI makes a move after the player"""
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game = start_resp.json()

    # Белые делают первый ход
    await client.post(f"/game/{game['id']}/move", json={"move": "e2e4"})

    # AI отвечает
    ai_resp = await client.post(f"/game/{game['id']}/ai-move")
    assert ai_resp.status_code == 200
    ai_data = ai_resp.json()

    assert len(ai_data["pgn"].split()) >= 2  # в PGN есть как минимум 2 хода


@pytest.mark.asyncio
async def test_get_game_state(client, test_user):
    """Test retrieving game state"""
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game = start_resp.json()

    state_resp = await client.get(f"/game/{game['id']}/state")
    assert state_resp.status_code == 200
    state_data = state_resp.json()

    assert state_data["fen"].startswith("rnbqkbnr")
    assert state_data["game_over"] is False
    assert state_data["result"] is None


@pytest.mark.asyncio
async def test_resign_game(client, test_user):
    """Test resigning an active game"""
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game = start_resp.json()

    resign_resp = await client.post(f"/game/{game['id']}/resign")
    assert resign_resp.status_code == 200
    resign_data = resign_resp.json()

    assert resign_data["game_over"] is True
    assert resign_data["result"] in ["1-0", "0-1"]


@pytest.mark.asyncio
async def test_make_move_after_game_over(client, test_user):
    # Создаем игру
    resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = resp.json()["id"]

    # Завершаем игру
    await client.post(f"/game/{game_id}/resign")

    # Попытка сделать ход после окончания игры
    move_resp = await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})
    assert move_resp.status_code == 400
    assert move_resp.json()["detail"] == "Invalid move or game not found."


@pytest.mark.asyncio
async def test_ai_move_after_game_over(client, test_user):
    resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_id = resp.json()["id"]

    # Завершаем игру
    await client.post(f"/game/{game_id}/resign")

    # AI ход невозможен
    ai_resp = await client.post(f"/game/{game_id}/ai-move")
    assert ai_resp.status_code == 400
    assert ai_resp.json()["detail"] == "AI move not possible or game not found"

