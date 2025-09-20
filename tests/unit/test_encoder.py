import chess

from app.ai.rl_agent.encoder import encode_board


def test_start_position_shape():
    board = chess.Board()
    tensor = encode_board(board)
    assert tensor.shape == (8, 8, 12)


def test_start_position_pawns():
    board = chess.Board()
    tensor = encode_board(board)

    # Белые пешки должны быть на второй линии (row=1)
    white_pawns_row = tensor[1, :, 0]
    assert white_pawns_row.sum() == 8

    # Чёрные пешки должны быть на седьмой линии (row=6)
    black_pawns_row = tensor[6, :, 6]
    assert black_pawns_row.sum() == 8


def test_single_move_updates_tensor():
    board = chess.Board()
    board.push_san("e4")
    tensor = encode_board(board)

    # Пешка е2 исчезла
    assert tensor[1, 4, 0] == 0.0
    # Пешка появилась на e4 (row=3, col=4)
    assert tensor[3, 4, 0] == 1.0
