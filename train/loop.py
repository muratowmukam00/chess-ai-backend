import os
import random

from tqdm import trange

from app.ai.random_agent import RandomAgent
from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment

EPISODES = 10000
MAX_MOVES = 200
EPSILON_START = 1.0
EPSILON_END = 0.05
EPSILON_DECAY = 0.9995
GAMMA = 0.99
LR = 1e-4
MIN_MEMORY_BEFORE_TRAIN = 64  # минимальная память перед обучением


def train():
    env = ChessEnvironment()
    agent = DQNAgent(lr=LR, gamma=GAMMA)
    opponent = RandomAgent()

    epsilon = EPSILON_START
    os.makedirs("artifacts/models", exist_ok=True)

    for episode in trange(1, EPISODES + 1):
        state = env.reset()
        done = False
        moves = 0
        total_reward = 0

        while not done and moves < MAX_MOVES:
            legal_moves = env.get_legal_moves()

            # --- ход агента ---
            if random.random() < epsilon:
                action_idx = random.choice(legal_moves)
            else:
                action_idx = agent.act(state, legal_moves, epsilon)

            next_state, reward, done = env.step(action_idx)

            # награда с небольшой корректировкой
            shaped_reward = reward + 0.1  # +0.1 за легальный ход

            # сохраняем опыт
            next_legal_moves = env.get_legal_moves()
            agent.remember(
                state, action_idx, shaped_reward, next_state, done, next_legal_moves
            )

            # тренируем только если достаточно опыта
            if len(agent.memory) >= MIN_MEMORY_BEFORE_TRAIN:
                agent.replay()

            state = next_state
            total_reward += reward
            moves += 1

            if done:
                break

            # --- ход соперника ---
            opp_action_idx = opponent.select_action(state, env.get_legal_moves())
            state, reward, done = env.step(opp_action_idx)
            total_reward += reward
            if done:
                break

        # уменьшаем epsilon
        if epsilon > EPSILON_END:
            epsilon *= EPSILON_DECAY

        # лог после каждой партии
        print(
            f"Эпизод {episode}: reward={total_reward:.2f}, moves={moves}, eps={epsilon:.3f}"
        )

        # сохраняем модель каждые 1000 эпизодов
        if episode % 1000 == 0:
            path = f"artifacts/models/episode_{episode}.pt"
            agent.save(path)
            print(f"✅ Модель сохранена: {path}")

    # финальная модель
    agent.save("artifacts/models/final_model.pt")
    print("🏁 Финальная модель сохранена!")


if __name__ == "__main__":
    train()
