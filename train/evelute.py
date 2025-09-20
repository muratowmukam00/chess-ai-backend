import torch
import numpy as np
from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment
from app.ai.random_agent import RandomAgent
import chess


def play_game(env, agent1, agent2, max_moves=200):
    state = env.reset()
    done = False
    moves = 0

    while not done and moves < max_moves:
        legal_moves = list(env.board.legal_moves)  # ✅ исправили вызов
        if not legal_moves:
            break

        if env.current_player == 1:
            action = agent1.select_action(state, legal_moves)
        else:
            action = agent2.select_action(state, legal_moves)

        next_state, reward, done = env.step(action)  # ✅ убрал "_"
        state = next_state
        moves += 1

    return reward


class EvalAgent:
    def __init__(self, agent, device="cpu"):
        self.agent = agent
        self.device = device

    def select_action(self, state, legal_moves):
        state_tensor = torch.FloatTensor(state).unsqueeze(0).to(self.device)

        # Используем model вместо q_network
        q_values = self.agent.model(state_tensor).detach().cpu().numpy()[0]

        # фильтруем только допустимые ходы
        legal_q = {}
        for move in legal_moves:
            idx = move.from_square * 64 + move.to_square
            legal_q[move] = q_values[idx]

        best_action = max(legal_q, key=legal_q.get)
        return best_action


def evaluate_model(model_path="artifacts/models/final_model.pt", games=20):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    env = ChessEnvironment()
    state_dim = env.state_size
    action_dim = env.action_size

    agent = DQNAgent(state_dim, action_dim)
    agent.load(model_path)

    rl_agent = EvalAgent(agent, device=device)
    random_agent = RandomAgent(env.action_size)  # ✅ теперь корректно

    results = []
    for _ in range(games):
        result = play_game(env, rl_agent, random_agent)
        results.append(result)


    avg_score = np.mean(results)
    print(f"Средний результат на {games} играх: {avg_score:.2f}")
    return avg_score


if __name__ == "__main__":
    evaluate_model()
