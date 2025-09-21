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

    def step(self, action_index: int):
        """
        Делаем ход в среде
        action_index — число от 0 до 4095 (from*64 + to)
        """
        from_square = action_index // 64
        to_square = action_index % 64
        move = chess.Move(from_square, to_square)

        # Запомним, кто ходит сейчас (до push)
        player = self.current_player
        reward = 0
        done = False

        if move not in self.board.legal_moves:
            # штрафуем за нелегальный ход, но игру не заканчиваем
            return self.get_state(), -2, False

        # проверяем, есть ли взятие
        captured_piece = self.board.piece_at(to_square)

        # делаем ход
        self.board.push(move)

        # награда за взятие фигуры
        if captured_piece:
            reward += self.get_piece_value(captured_piece.piece_type)

        # небольшой бонус за любой легальный ход
        reward += 0.1

        # проверка конца игры
        if self.board.is_checkmate():
            reward = 10 if player == 1 else -10
            done = True
        elif (
            self.board.is_stalemate()
            or self.board.is_insufficient_material()
            or self.board.is_seventyfive_moves()
        ):
            reward = 0
            done = True

        return self.get_state(), reward, done

    def get_state(self):
        """Преобразуем доску в вектор для нейросети"""
        state = np.zeros(64, dtype=int)
        for square, piece in self.board.piece_map().items():
            state[square] = piece.piece_type * (1 if piece.color else -1)
        return state

    def get_piece_value(self, piece_type):
        """Ценность фигур для наград"""
        values = {
            chess.PAWN: 1,
            chess.KNIGHT: 3,
            chess.BISHOP: 3,
            chess.ROOK: 5,
            chess.QUEEN: 9,
            chess.KING: 0,
        }
        return values.get(piece_type, 0)

    def get_legal_moves(self):
        """Возвращает список допустимых индексов ходов"""
        return [m.from_square * 64 + m.to_square for m in self.board.legal_moves]
