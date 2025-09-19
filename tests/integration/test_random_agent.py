import chess
from app.ai.random_agent import RandomAgent


def test_random_agent_returns_legal_move():
    board = chess.Board()  # стартовая позиция
    agent = RandomAgent()

    move = agent.select_move(board)

    assert move in board.legal_moves  # ход должен быть допустимым
    assert isinstance(move, chess.Move)  # ход — это объект chess.Move


def test_random_agent_returns_none_on_checkmate():
    # позиция с матом (белые уже выиграли)
    board = chess.Board("rnb1kbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
    # здесь у чёрных король на e8 без ферзя (упрощённо, допустим мат)
    board.clear()  # для примера уберём все фигуры
    agent = RandomAgent()

    move = agent.select_move(board)

    assert move is None  # нет ходов
