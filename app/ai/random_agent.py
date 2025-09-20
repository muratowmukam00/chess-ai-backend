import random
import chess


class RandomAgent:
    def __init__(self, action_size: int | None = None):
        """
        :param action_size: размерность действий (для совместимости с RL), можно не указывать
        """
        self.action_size = action_size

    def select_action(self, state, legal_moves):
        """Выбор случайного действия из списка допустимых"""
        if not legal_moves:  # нет доступных ходов
            return None
        return random.choice(legal_moves)

    def select_move(self, board: chess.Board) -> chess.Move | None:
        """Выбирает случайный допустимый ход и возвращает объект Move"""
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            return None
        return random.choice(legal_moves)
