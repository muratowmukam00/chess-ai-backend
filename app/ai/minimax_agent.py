import chess
import math

class MinimaxAgent:
    def __init__(self, depth: int = 2):
        self.depth = depth

    def evaluate_board(self, board: chess.Board) -> int:
        """Ýönekeý baha funksiýasy: figuralaryň bahalaryna görä hasaplaýar"""
        values = {
            chess.PAWN: 1,
            chess.KNIGHT: 3,
            chess.BISHOP: 3,
            chess.ROOK: 5,
            chess.QUEEN: 9,
            chess.KING: 0,
        }
        score = 0
        for piece_type in values:
            score += len(board.pieces(piece_type, chess.WHITE)) * values[piece_type]
            score -= len(board.pieces(piece_type, chess.BLACK)) * values[piece_type]
        return score

    def minimax(self, board: chess.Board, depth: int, alpha: int, beta: int, maximizing: bool):
        if depth == 0 or board.is_game_over():
            return self.evaluate_board(board), None

        best_move = None
        if maximizing:
            max_eval = -math.inf
            for move in board.legal_moves:
                board.push(move)
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, False)
                board.pop()
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_move
        else:
            min_eval = math.inf
            for move in board.legal_moves:
                board.push(move)
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, True)
                board.pop()
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval, best_move

    def select_move(self, board: chess.Board) -> chess.Move:
        """Esasy metoda — iň gowy hereketi saýlaýar"""
        _, move = self.minimax(board, self.depth, -math.inf, math.inf, board.turn == chess.WHITE)
        return move
