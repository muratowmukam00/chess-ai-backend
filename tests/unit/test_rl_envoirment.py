import chess
from app.ai.rl_agent import ChessEnvironment

def test_chess_environment_init():
    env = ChessEnvironment()
    # Проверяем, что board создан и это объект chess.Board
    assert isinstance(env.board, chess.Board)
    # Проверяем, что state_size = 64
    assert env.state_size == 64

def test_chess_environment_board_reset():
    env = ChessEnvironment()
    # Сделаем ход
    env.board.push_san("e4")
    # Сбросим доску вручную
    env.board.reset()
    # Проверяем, что доска вернулась к стартовой позиции
    assert env.board.fen() == chess.STARTING_FEN
