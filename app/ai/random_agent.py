import random

import chess


class RandomAgent:
    """
    A simple chess AI that selects a random legal move.
    """

    def select_move(self, board: chess.Board) -> chess.Move | None:
        """
        Selects a random legal move from the current board state.

        Args:
            board (chess.Board): The current chess board state.

        Returns:
            chess.Move | None: A randomly chosen move, or None if no legal moves are available.
        """
        legal_moves = list(board.legal_moves)  # all possible moves in current position
        if not legal_moves:  # if no moves left (checkmate/stalemate)
            return None
        return random.choice(legal_moves)  # choose one random move
