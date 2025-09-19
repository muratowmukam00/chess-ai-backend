import pytest

@pytest.mark.asyncio
async def test_ai_move(client, test_user):
    # Täze oýun başla
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_data = start_resp.json()
    game_id = game_data["id"]

    # Ilki adam hereket etmeli
    move_resp = await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})
    move_state = move_resp.json()
    old_fen = move_state["fen"]
    old_pgn = move_state["pgn"]

    # AI hereket etsin
    resp = await client.post(f"/game/{game_id}/ai-move")
    assert resp.status_code == 200
    data = resp.json()

    # PGN öňküden başga bolmaly
    assert data["pgn"] != old_pgn
    assert " " in data["pgn"]  # adam + AI hereketi görünmeli

    # FEN üýtgemeli
    assert data["fen"] != old_fen

    # Eger oýun gutarsa result boş bolmaly däl
    if data["game_over"]:
        assert data["result"] in ("1-0", "0-1", "1/2-1/2")
    else:
        assert data["result"] is None



@pytest.mark.asyncio
async def test_ai_minimax_move(client, test_user):
    # Täze oýun başla
    start_resp = await client.post("/game/start", json={"white_id": test_user["id"]})
    game_data = start_resp.json()
    game_id = game_data["id"]

    # Ilki adam hereket etmeli
    move_resp = await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})
    move_state = move_resp.json()
    old_fen = move_state["fen"]
    old_pgn = move_state["pgn"]

    # Minimax AI hereket etsin
    resp = await client.post(f"/game/{game_id}/ai-move?level=minimax")
    assert resp.status_code == 200
    data = resp.json()

    # PGN öňküden başga bolmaly
    assert data["pgn"] != old_pgn
    assert " " in data["pgn"]  # adam + AI hereketi görünmeli

    # FEN üýtgemeli
    assert data["fen"] != old_fen

    # Eger oýun gutarsa result boş bolmaly däl
    if data["game_over"]:
        assert data["result"] in ("1-0", "0-1", "1/2-1/2")
    else:
        assert data["result"] is None

