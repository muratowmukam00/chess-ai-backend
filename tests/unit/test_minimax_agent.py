import chess
from app.ai.minimax_agent import MinimaxAgent

def test_minimax_returns_legal_move():
    board = chess.Board()
    agent = MinimaxAgent(depth=1)
    move = agent.select_move(board)
    assert move in board.legal_moves
