import chess
import numpy as np


class ChessEnvironment:
    def __init__(self):
        self.board = chess.Board()
        self.state_size = 64  # размер вектора состояния
        self.action_size = 64 * 64  # всего возможных действий

    @property
    def current_player(self):
        """Возвращает текущего игрока: 1 для белых, -1 для чёрных"""
        return 1 if self.board.turn else -1

    def reset(self):
        """Начинаем новую партию"""
        self.board.reset()
        return self.get_state()

    def step(self, move):
        """
        Делаем ход в среде
        move — это объект chess.Move
        """
        if move not in self.board.legal_moves:
            raise ValueError("Нелегальный ход")

        self.board.push(move)
        reward = self.get_reward()
        done = self.board.is_game_over()
        return self.get_state(), reward, done

    def get_state(self):
        """Преобразуем доску в вектор для нейросети"""
        state = np.zeros(64, dtype=int)
        for i, piece in enumerate(self.board.piece_map().values()):
            state[i] = piece.piece_type * (1 if piece.color else -1)
        return state

    def get_reward(self):
        if not self.board.is_game_over():
            return 0
        result = self.board.result()
        if result == "1-0":
            return 1
        elif result == "0-1":
            return -1
        else:
            return 0

    def get_legal_moves(self):
        """Возвращает список всех допустимых ходов"""
        return list(self.board.legal_moves)
