# tests/test_auth.py

import pytest
from httpx import AsyncClient

# Фикстуры client и test_user_data будут автоматически предоставлены pytest


@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient, test_user_data: dict):
    """
    Проверяет успешную регистрацию нового пользователя.
    """
    response = await client.post("/auth/register", json=test_user_data)

    assert response.status_code == 200
    user_data = response.json()

    assert "id" in user_data
    assert user_data["email"] == test_user_data["email"]
    assert user_data["username"] == test_user_data["username"]
    assert "password" not in user_data  # Убедимся, что пароль не возвращается


@pytest.mark.asyncio
async def test_register_duplicate_email_and_username(
    client: AsyncClient, test_user_data: dict
):
    """
    Проверяет, что нельзя зарегистрировать пользователя с уже существующим email и username.
    """
    # Регистрируем пользователя первый раз
    await client.post("/auth/register", json=test_user_data)

    # Повторная попытка с тем же email
    response_email = await client.post("/auth/register", json=test_user_data)
    assert response_email.status_code == 400
    assert response_email.json()["detail"] == "Email already registered"

    # Повторная попытка с тем же username
    duplicate_username_data = test_user_data.copy()
    duplicate_username_data["email"] = "another@example.com"
    response_username = await client.post(
        "/auth/register", json=duplicate_username_data
    )
    assert response_username.status_code == 400
    assert response_username.json()["detail"] == "Username already taken"


@pytest.mark.asyncio
async def test_login_user_success(client: AsyncClient, test_user_data: dict):
    """
    Проверяет успешный логин пользователя и получение токена.
    """
    # Сначала регистрируем пользователя
    await client.post("/auth/register", json=test_user_data)

    # Теперь логинимся
    login_data = {
        "email": test_user_data["email"],
        "password": test_user_data["password"],
    }
    response = await client.post("/auth/login", json=login_data)

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient, test_user_data: dict):
    """
    Проверяет ошибки логина при неверных данных.
    """
    # Регистрируем пользователя
    await client.post("/auth/register", json=test_user_data)

    # Неверный пароль
    login_data_bad_password = {
        "email": test_user_data["email"],
        "password": "wrong_password",
    }
    response_bad_password = await client.post(
        "/auth/login", json=login_data_bad_password
    )
    assert response_bad_password.status_code == 401
    assert response_bad_password.json()["detail"] == "Invalid email or password"

    # Несуществующий email
    login_data_non_existent = {
        "email": "nonexistent@example.com",
        "password": test_user_data["password"],
    }
    response_non_existent = await client.post(
        "/auth/login", json=login_data_non_existent
    )
    assert response_non_existent.status_code == 401
    assert response_non_existent.json()["detail"] == "Invalid email or password"


@pytest.mark.asyncio
async def test_read_current_user_with_valid_token(
    client: AsyncClient, test_user_data: dict
):
    """
    Проверяет доступ к защищённому эндпоинту с валидным токеном.
    """
    # Регистрируем и логинимся
    await client.post("/auth/register", json=test_user_data)
    login_response = await client.post(
        "/auth/login",
        json={"email": test_user_data["email"], "password": test_user_data["password"]},
    )
    token = login_response.json()["access_token"]

    # Используем токен для доступа к /me
    headers = {"Authorization": f"Bearer {token}"}
    me_response = await client.get("/auth/me", headers=headers)

    assert me_response.status_code == 200
    user_data = me_response.json()
    assert user_data["email"] == test_user_data["email"]
    assert user_data["username"] == test_user_data["username"]


@pytest.mark.asyncio
async def test_read_current_user_without_token(client: AsyncClient):
    """
    Проверяет отказ в доступе к защищённому эндпоинту без токена.
    """
    response = await client.get("/auth/me")

    assert response.status_code == 401
    assert "detail" in response.json()
    assert "Not authenticated" in response.json()["detail"]


@pytest.mark.asyncio
async def test_read_current_user_with_invalid_token(client: AsyncClient):
    """
    Проверяет отказ в доступе с невалидным токеном.
    """
    headers = {"Authorization": "Bearer invalid_token_123"}
    response = await client.get("/auth/me", headers=headers)

    assert response.status_code == 401
    assert "detail" in response.json()
    assert "Invalid authentication credentials" in response.json()["detail"]
