from typing import Optional

import chess
from sqlalchemy.orm import Session

from app.db.models.game import Game
from app.schemas.game import GameState


class GameService:
    @staticmethod
    def start_new_game(db: Session, player_id: int) -> Game:
        """Создает новую игру в БД и возвращает ее."""
        new_game = Game(
            white_id=player_id,
            black_id=None,
            fen=chess.STARTING_FEN,
            pgn="",
            result=None,
        )
        db.add(new_game)
        db.commit()
        db.refresh(new_game)
        return new_game

    @staticmethod
    def get_game(db: Session, game_id: int) -> Optional[Game]:
        """Находит игру по ID."""
        return db.query(Game).filter(Game.id == game_id).first()

    @staticmethod
    def make_move(db: Session, game_id: int, move_uci: str) -> Optional[GameState]:
        """Выполняет ход и обновляет игру в БД."""
        game = GameService.get_game(db, game_id)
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

        # Обновляем PGN и FEN
        game.pgn += move.uci() + " "
        game.fen = board.fen()

        if board.is_game_over():
            game.result = board.result()

        db.add(game)
        db.commit()
        db.refresh(game)

        return GameState(
            fen=game.fen,
            pgn=game.pgn,
            game_over=board.is_game_over(),
            result=game.result,
        )

    @staticmethod
    def get_game_state(db: Session, game_id: int) -> Optional[GameState]:
        """Получает состояние игры из БД."""
        game = GameService.get_game(db, game_id)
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
    def resign_game(db: Session, game_id: int) -> Optional[GameState]:
        """Игрок сдается."""
        game = GameService.get_game(db, game_id)
        if not game or game.result:
            return None

        game.result = "0-1" if chess.Board(game.fen).turn == chess.WHITE else "1-0"

        db.add(game)
        db.commit()
        db.refresh(game)

        return GameState(fen=game.fen, pgn=game.pgn, game_over=True, result=game.result)
