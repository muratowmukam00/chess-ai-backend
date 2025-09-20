import random

import chess

from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment


def play_one_game():
    env = ChessEnvironment()
    agent = DQNAgent()

    state = env.reset()
    done = False
    move_count = 0

    print("🚀 Начало партии")
    print(env.board)

    while not done and move_count < 50:  # ограничим 50 ходами
        legal_moves = list(env.board.legal_moves)

        if env.board.turn == chess.WHITE:
            # агент играет за белых
            action = agent.act(state, legal_moves)
        else:
            # чёрные ходят случайно
            action = random.choice(legal_moves)

        next_state, reward, done = env.step(action)
        state = next_state
        move_count += 1

        print(f"\nХод {move_count}: {action}")
        print(env.board)

    print("✅ Партия завершена")
    print(
        "Результат:", env.board.result() if env.board.is_game_over() else "не закончена"
    )


if __name__ == "__main__":
    play_one_game()
