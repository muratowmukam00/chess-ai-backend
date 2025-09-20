import chess
class ChessEnvironment:
    def __init__(self):
        self.board = chess.Board()
        self.state_size = 64  # потому что get_state возвращает вектор длины 64
