import numpy as np
import torch
from tqdm import trange

from app.ai.random_agent import RandomAgent
from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment


def play_game(env, agent1, agent2, max_moves=200):
    state = env.reset()
    done = False
    moves = 0
    total_reward = 0

    while not done and moves < max_moves:
        legal_moves_list = env.get_legal_moves()
        if not legal_moves_list:
            break

        # Выбираем агента для текущего хода
        if env.current_player == 1:
            action_idx = agent1.select_action(state, legal_moves_list)
        else:
            action_idx = agent2.select_action(state, legal_moves_list)

        # Делаем шаг в среде
        next_state, reward, done = env.step(action_idx)
        total_reward += reward
        state = next_state
        moves += 1

    # Оценка результата по победе/ничьей/поражению
    if env.board.is_checkmate():
        if env.current_player == 1:  # Игрок, который должен ходить, проиграл
            total_reward = -10
        else:
            total_reward = 10
    elif (
        env.board.is_stalemate()
        or env.board.is_insufficient_material()
        or env.board.is_seventyfive_moves()
    ):
        total_reward = 0

    return total_reward


class EvalAgent:
    def __init__(self, agent, device="cpu"):
        self.agent = agent
        self.device = device

    def select_action(self, state, legal_moves):
        state_tensor = torch.FloatTensor(state).unsqueeze(0).to(self.device)
        q_values = self.agent.model(state_tensor).detach().cpu().numpy()[0]

        # legal_moves уже индексы, выбираем наилучший
        best_action_index = max(legal_moves, key=lambda idx: q_values[idx])
        return best_action_index


def evaluate_model(model_path="artifacts/models/final_model.pt", games=20):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    env = ChessEnvironment()
    state_dim = env.state_size
    action_dim = env.action_size

    print(f"Загрузка модели из {model_path}...")
    agent = DQNAgent(state_dim, action_dim)
    agent.load(model_path)
    print("Модель успешно загружена.")

    rl_agent = EvalAgent(agent, device=device)
    random_agent = RandomAgent(env.action_size)

    results = []
    print(f"Начинается оценка модели на {games} играх...")
    for i in trange(games):
        result = play_game(env, rl_agent, random_agent)
        results.append(result)
        print(f"Игра {i+1}/{games} завершена. Результат: {result}")

    avg_score = np.mean(results)
    print(f"\nСредний результат на {games} играх: {avg_score:.2f}")
    return avg_score


if __name__ == "__main__":
    evaluate_model()
