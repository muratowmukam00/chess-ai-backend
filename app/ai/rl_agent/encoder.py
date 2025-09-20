import chess
import numpy as np

PIECE_TO_PLANE = {
    "P": 0,  # белая пешка
    "N": 1,  # белый конь
    "B": 2,  # белый слон
    "R": 3,  # белая ладья
    "Q": 4,  # белый ферзь
    "K": 5,  # белый король
    "p": 6,  # чёрная пешка
    "n": 7,  # чёрный конь
    "b": 8,  # чёрный слон
    "r": 9,  # чёрная ладья
    "q": 10,  # чёрный ферзь
    "k": 11,  # чёрный король
}


def encode_board(board: chess.Board) -> np.ndarray:
    """
    Преобразует шахматную доску в тензор (8, 8, 12).
    - 8x8 клетки
    - 12 каналов (по типам фигур)
    """
    tensor = np.zeros((8, 8, 12), dtype=np.float32)

    for square, piece in board.piece_map().items():
        row = square // 8  # БЕЗ переворота
        col = square % 8
        plane = PIECE_TO_PLANE[piece.symbol()]
        tensor[row, col, plane] = 1.0

    return tensor
