import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.game import Game
from app.db.models.user import User


@pytest.mark.asyncio
async def test_start_new_game(client: AsyncClient, db_session: AsyncSession):
    """Тест на создание новой игры в базе данных."""
    user = User(
        email="white@test.com",
        username="white_player",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    response = await client.post("/game/start", json={"player_id": user.id})
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["fen"] == "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    assert data["result"] is None

    # Проверка, что игра создана в БД
    stmt = select(Game).where(Game.id == data["id"])
    result = await db_session.execute(stmt)
    game = result.scalar_one_or_none()
    assert game is not None
    assert game.white_id == user.id


@pytest.mark.asyncio
async def test_make_valid_move(client: AsyncClient, db_session: AsyncSession):
    """Тест на выполнение валидного хода."""
    user = User(
        email="test@test.com",
        username="test_player",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    start_response = await client.post("/game/start", json={"player_id": user.id})
    game_id = start_response.json()["id"]

    move_response = await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})
    assert move_response.status_code == 200
    data = move_response.json()
    assert data["fen"] == "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"
    assert data["game_over"] is False

    # Проверка, что FEN обновлен в БД
    stmt = select(Game).where(Game.id == game_id)
    result = await db_session.execute(stmt)
    game = result.scalar_one_or_none()
    assert game.fen == data["fen"]


@pytest.mark.asyncio
async def test_make_invalid_move(client: AsyncClient, db_session: AsyncSession):
    """Тест на выполнение невалидного хода."""
    user = User(
        email="user@test.com",
        username="user_player",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    start_response = await client.post("/game/start", json={"player_id": user.id})
    game_id = start_response.json()["id"]

    move_response = await client.post(
        f"/game/{game_id}/move", json={"move": "e2e5"}
    )  # Невалидный ход
    assert move_response.status_code == 400
    assert move_response.json()["detail"] == "Неверный ход или игра не найдена."


@pytest.mark.asyncio
async def test_get_game_state(client: AsyncClient, db_session: AsyncSession):
    """Тест на получение состояния игры."""
    user = User(
        email="another@test.com",
        username="another_player",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    start_response = await client.post("/game/start", json={"player_id": user.id})
    game_id = start_response.json()["id"]

    await client.post(f"/game/{game_id}/move", json={"move": "e2e4"})

    state_response = await client.get(f"/game/{game_id}/state")
    assert state_response.status_code == 200
    data = state_response.json()
    assert data["fen"] == "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"
    assert data["game_over"] is False


@pytest.mark.asyncio
async def test_resign_game(client: AsyncClient, db_session: AsyncSession):
    """Тест на сдачу игры."""
    user = User(
        email="resign@test.com",
        username="resign_player",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    start_response = await client.post("/game/start", json={"player_id": user.id})
    game_id = start_response.json()["id"]

    resign_response = await client.post(f"/game/{game_id}/resign")
    assert resign_response.status_code == 200
    data = resign_response.json()
    assert data["game_over"] is True
    assert data["result"] == "0-1"

    # Проверка, что результат обновлен в БД
    stmt = select(Game).where(Game.id == game_id)
    result = await db_session.execute(stmt)
    game = result.scalar_one_or_none()
    assert game.result == "0-1"


@pytest.mark.asyncio
async def test_game_ends_in_checkmate(client: AsyncClient, db_session: AsyncSession):
    """Тест на окончание игры матом (Fool's Mate)."""
    user = User(
        email="mate@test.com",
        username="mate_player",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    start_response = await client.post("/game/start", json={"player_id": user.id})
    game_id = start_response.json()["id"]

    await client.post(f"/game/{game_id}/move", json={"move": "f2f3"})
    await client.post(f"/game/{game_id}/move", json={"move": "e7e5"})
    await client.post(f"/game/{game_id}/move", json={"move": "g2g4"})

    final_move_response = await client.post(
        f"/game/{game_id}/move", json={"move": "d8h4"}
    )

    assert final_move_response.status_code == 200
    data = final_move_response.json()
    assert data["game_over"] is True
    assert data["result"] == "0-1"

    # Проверка, что результат обновлен в БД
    stmt = select(Game).where(Game.id == game_id)
    result = await db_session.execute(stmt)
    game = result.scalar_one_or_none()
    assert game.result == "0-1"
