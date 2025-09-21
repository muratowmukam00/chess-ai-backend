# # tests/unit/test_auth_service.py
#
# import pytest
# from unittest.mock import AsyncMock, patch, MagicMock
#
# from app.services.auth_service import register_user, login_user
# from app.schemas.user import UserCreate, UserLogin, UserResponse
# from app.db.models.user import User
#
#
# @pytest.mark.asyncio
# async def test_register_user_success():
#     db = AsyncMock()
#     db.execute.return_value.scalars.return_value.first.return_value = None  # пользователь не существует
#     db.commit = AsyncMock()
#     db.refresh = AsyncMock()
#
#     user_in = UserCreate(email="test@example.com", username="testuser", password="secret")
#
#     with patch("app.services.auth_service.get_password_hash", return_value="hashed_pw"):
#         user_resp = await register_user(user_in, db)
#
#     db.add.assert_called_once()
#     db.commit.assert_called_once()
#     db.refresh.assert_called_once()
#
#     assert isinstance(user_resp, UserResponse)
#     assert user_resp.email == "test@example.com"
#     assert user_resp.username == "testuser"
#
#
# @pytest.mark.asyncio
# async def test_register_user_duplicate_email():
#     db = AsyncMock()
#     db.execute.return_value.scalars.return_value.first.side_effect = [User(), None]  # email занят
#
#     user_in = UserCreate(email="test@example.com", username="testuser", password="secret")
#
#     with patch("app.services.auth_service.get_password_hash", return_value="hashed_pw"):
#         with pytest.raises(ValueError, match="Email already registered"):
#             await register_user(user_in, db)
#
#
# @pytest.mark.asyncio
# async def test_register_user_duplicate_username():
#     db = AsyncMock()
#     db.execute.return_value.scalars.return_value.first.side_effect = [None, User()]  # username занят
#
#     user_in = UserCreate(email="test@example.com", username="testuser", password="secret")
#
#     with patch("app.services.auth_service.get_password_hash", return_value="hashed_pw"):
#         with pytest.raises(ValueError, match="Username already taken"):
#             await register_user(user_in, db)
#
#
# @pytest.mark.asyncio
# async def test_login_user_success():
#     db = AsyncMock()
#     user_obj = User(id=1, email="test@example.com", username="testuser", hashed_password="hashed_pw")
#     db.execute.return_value.scalars.return_value.first.return_value = user_obj
#
#     user_in = UserLogin(email="test@example.com", password="secret")
#
#     with patch("app.services.auth_service.verify_password", return_value=True), \
#          patch("app.services.auth_service.create_access_token", return_value="token123"):
#         token = await login_user(user_in, db)
#
#     assert token == "token123"
#
#
# @pytest.mark.asyncio
# async def test_login_user_invalid_email():
#     db = AsyncMock()
#     db.execute.return_value.scalars.return_value.first.return_value = None
#
#     user_in = UserLogin(email="no@example.com", password="secret")
#
#     with pytest.raises(ValueError, match="Invalid email or password"):
#         await login_user(user_in, db)
#
#
# @pytest.mark.asyncio
# async def test_login_user_invalid_password():
#     db = AsyncMock()
#     user_obj = User(id=1, email="test@example.com", username="testuser", hashed_password="hashed_pw")
#     db.execute.return_value.scalars.return_value.first.return_value = user_obj
#
#     user_in = UserLogin(email="test@example.com", password="wrongpw")
#
#     with patch("app.services.auth_service.verify_password", return_value=False):
#         with pytest.raises(ValueError, match="Invalid email or password"):
#             await login_user(user_in, db)
