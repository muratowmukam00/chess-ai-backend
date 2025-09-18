import chess
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.random_agent import RandomAgent
from app.ai.minimax_agent import MinimaxAgent
from app.db.models.game import Game
from app.schemas.game import GameState


class AIService:
    _agents = {
        "random": RandomAgent,
        "minimax": MinimaxAgent,
    }

    @classmethod
    def get_agent(cls, level: str):
        try:
            return cls._agents[level]()
        except KeyError:
            raise ValueError(f"Unknown AI level: {level}")

    @classmethod
    async def make_ai_move(cls, db: AsyncSession, game_id: int, level: str = "random") -> GameState | None:
        """
        Make a move for AI using the configured agent.
        """
        game = await db.get(Game, game_id)
        if not game or game.result:
            return None

        board = chess.Board(game.fen)

        agent = cls.get_agent(level)
        move = agent.select_move(board)
        if move is None:
            return None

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
