import chess
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.random_agent import RandomAgent
from app.db.models.game import Game
from app.schemas.game import GameState
from app.ai.rl_agent.envoirment import ChessEnvironment


class AIService:
    env = ChessEnvironment()
    agent = RandomAgent(env.action_size)

    @staticmethod
    async def make_ai_move(db: AsyncSession, game_id: int) -> GameState | None:
        """
        Make a move for AI using the configured agent.

        Args:
            db (AsyncSession): SQLAlchemy async session.
            game_id (int): The ID of the game.

        Returns:
            GameState | None: Updated game state after AI move, or None if move is not possible.
        """
        game = await db.get(Game, game_id)
        if not game or game.result:
            return None

        board = chess.Board(game.fen)

        move = AIService.agent.select_move(board)
        if move is None:
            return None  # no legal moves → game over

        board.push(move)

        game.pgn += move.uci() + " "
        game.fen = board.fen()

        if board.is_game_over():
            game.result = board.result()

        await db.commit()
        await db.refresh(game)

        return GameState(
            fen=game.fen,
            pgn=game.pgn,
            game_over=board.is_game_over(),
            result=game.result,
        )
