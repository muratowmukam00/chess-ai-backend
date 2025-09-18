from typing import Optional

import chess
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.game import Game
from app.schemas.game import GameState


class GameService:
    @staticmethod
    async def start_new_game(db: AsyncSession, white_id: int) -> Game:
        new_game = Game(
            white_id=white_id,
            black_id=None,
            fen=chess.STARTING_FEN,
            pgn="",
            result=None,
        )
        db.add(new_game)
        await db.commit()
        await db.refresh(new_game)
        return new_game

    @staticmethod
    async def get_game(db: AsyncSession, game_id: int) -> Optional[Game]:
        return await db.get(Game, game_id)

    @staticmethod
    async def make_move(
        db: AsyncSession, game_id: int, move_uci: str
    ) -> Optional[GameState]:
        game = await GameService.get_game(db, game_id)
        if not game or game.result:
            return None

        board = chess.Board(game.fen)
        try:
            move = chess.Move.from_uci(move_uci)
            if move not in board.legal_moves:
                return None
        except ValueError:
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

    @staticmethod
    async def get_game_state(db: AsyncSession, game_id: int) -> Optional[GameState]:
        game = await GameService.get_game(db, game_id)
        if not game:
            return None

        board = chess.Board(game.fen)
        return GameState(
            fen=game.fen,
            pgn=game.pgn,
            game_over=board.is_game_over(),
            result=game.result,
        )

    @staticmethod
    async def resign_game(db: AsyncSession, game_id: int) -> Optional[GameState]:
        game = await GameService.get_game(db, game_id)
        if not game or game.result:
            return None

        board = chess.Board(game.fen)
        game.result = "0-1" if board.turn == chess.WHITE else "1-0"

        await db.commit()
        await db.refresh(game)

        return GameState(fen=game.fen, pgn=game.pgn, game_over=True, result=game.result)
